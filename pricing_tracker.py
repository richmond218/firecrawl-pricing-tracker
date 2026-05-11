"""Competitor SaaS pricing tracker built on Firecrawl.

Scrapes pricing pages, extracts structured tier data using LLM extraction,
snapshots to JSON, diffs against the prior run, and posts changes to Discord.

Run:
    python pricing_tracker.py             # scrape + diff + notify
    python pricing_tracker.py --no-notify # local-only run, useful for CI
    python pricing_tracker.py --init      # establish baseline (no diff/notify)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import requests
import yaml
from firecrawl import Firecrawl
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
SNAPSHOTS = ROOT / "snapshots"
CONFIG = ROOT / "competitors.yaml"


class PricingTier(BaseModel):
    name: str = Field(description="The plan/tier name, e.g. 'Pro', 'Team', 'Enterprise'")
    price: str = Field(description="The displayed price string including currency and period, e.g. '$20/mo' or 'Custom'")
    description: str | None = Field(default=None, description="Short marketing description of the tier")
    highlights: list[str] = Field(default_factory=list, description="Top 3-5 bullet features highlighted on the tier card")


class PricingPage(BaseModel):
    product: str = Field(description="Product or company name")
    tiers: list[PricingTier] = Field(description="All visible pricing tiers in display order")


@dataclass
class Snapshot:
    captured_at: str
    competitors: dict[str, dict[str, Any]]

    def save(self, path: Path) -> None:
        path.write_text(json.dumps({"captured_at": self.captured_at, "competitors": self.competitors}, indent=2))

    @classmethod
    def load(cls, path: Path) -> "Snapshot":
        raw = json.loads(path.read_text())
        return cls(captured_at=raw["captured_at"], competitors=raw["competitors"])


def load_competitors() -> list[dict[str, str]]:
    if not CONFIG.exists():
        sys.exit(f"Missing config at {CONFIG}. See competitors.yaml.example")
    return yaml.safe_load(CONFIG.read_text())["competitors"]


def scrape_one(app: Firecrawl, name: str, url: str) -> dict[str, Any]:
    result = app.scrape(
        url,
        formats=[{"type": "json", "schema": PricingPage.model_json_schema()}],
        only_main_content=True,
        timeout=120_000,
    )
    payload = result.json if hasattr(result, "json") else result.get("json")
    if not payload:
        raise RuntimeError(f"No structured payload returned for {name} at {url}")
    return payload


def latest_snapshot() -> Snapshot | None:
    if not SNAPSHOTS.exists():
        return None
    files = sorted(p for p in SNAPSHOTS.glob("*.json"))
    return Snapshot.load(files[-1]) if files else None


def diff_tiers(old: list[dict], new: list[dict]) -> list[str]:
    """Return human-readable change lines between two tier lists."""
    old_by_name = {t["name"]: t for t in old}
    new_by_name = {t["name"]: t for t in new}
    changes: list[str] = []
    for name in sorted(set(old_by_name) | set(new_by_name)):
        before, after = old_by_name.get(name), new_by_name.get(name)
        if before is None:
            changes.append(f"+ added tier '{name}' at {after.get('price')}")
        elif after is None:
            changes.append(f"- removed tier '{name}' (was {before.get('price')})")
        elif before.get("price") != after.get("price"):
            changes.append(f"~ '{name}' price {before.get('price')} → {after.get('price')}")
    return changes


def diff_snapshots(old: Snapshot, new: Snapshot) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for product, page in new.competitors.items():
        prior_page = old.competitors.get(product)
        if not prior_page:
            out[product] = [f"+ new product tracked"]
            continue
        changes = diff_tiers(prior_page.get("tiers", []), page.get("tiers", []))
        if changes:
            out[product] = changes
    return out


def notify_discord(diff: dict[str, list[str]], webhook_url: str) -> None:
    if not diff:
        return
    lines = ["**Competitor pricing changes detected**"]
    for product, changes in diff.items():
        lines.append(f"\n__{product}__")
        lines.extend(f"  {c}" for c in changes)
    body = "\n".join(lines)
    resp = requests.post(webhook_url, json={"content": body[:1900]}, timeout=30)
    resp.raise_for_status()


def run(notify: bool, baseline_only: bool) -> int:
    api_key = os.environ.get("FIRECRAWL_API_KEY")
    if not api_key:
        sys.exit("Set FIRECRAWL_API_KEY in your environment or .env file")
    webhook = os.environ.get("DISCORD_WEBHOOK_URL")
    if notify and not webhook:
        print("DISCORD_WEBHOOK_URL not set — running without notifications")
        notify = False

    SNAPSHOTS.mkdir(exist_ok=True)
    app = Firecrawl(api_key=api_key)

    competitors = load_competitors()
    now = datetime.now(timezone.utc).isoformat()
    print(f"Scraping {len(competitors)} pricing pages at {now}")

    captured: dict[str, dict[str, Any]] = {}
    for c in competitors:
        try:
            print(f"  → {c['name']}: {c['url']}")
            captured[c["name"]] = scrape_one(app, c["name"], c["url"])
        except Exception as exc:
            print(f"    failed: {exc}")

    snap = Snapshot(captured_at=now, competitors=captured)
    out_path = SNAPSHOTS / f"{now.replace(':', '-')}.json"
    snap.save(out_path)
    print(f"Wrote snapshot {out_path.name}")

    if baseline_only:
        return 0

    prior = latest_snapshot()
    # We just wrote the latest — pull the one before it.
    files = sorted(SNAPSHOTS.glob("*.json"))
    if len(files) < 2:
        print("No prior snapshot to diff against — call --init or rerun tomorrow.")
        return 0
    prior = Snapshot.load(files[-2])

    diff = diff_snapshots(prior, snap)
    if not diff:
        print("No changes detected.")
        return 0

    print("\nChanges detected:")
    for product, changes in diff.items():
        print(f"\n  {product}")
        for c in changes:
            print(f"    {c}")

    if notify:
        notify_discord(diff, webhook)
        print("\nPosted to Discord.")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-notify", dest="notify", action="store_false")
    parser.add_argument("--init", dest="baseline_only", action="store_true", help="Capture baseline only")
    args = parser.parse_args()
    sys.exit(run(notify=args.notify, baseline_only=args.baseline_only))


if __name__ == "__main__":
    main()

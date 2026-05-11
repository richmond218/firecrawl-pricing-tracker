# Firecrawl Pricing Tracker

Track competitor SaaS pricing changes automatically. Uses [Firecrawl](https://firecrawl.dev) to scrape pricing pages, an LLM-extraction schema to pull structured tier data, and a JSON snapshot diff to spot changes — then posts a clean summary to Discord.

A single-file Python example (~150 LOC) demonstrating **LLM-structured extraction**, **scheduled crawls**, and **downstream alerting** with the Firecrawl Python SDK.

> Built as a worked example for the [Firecrawl example bounty](https://github.com/mendableai/firecrawl/issues/616).

---

## What it does

1. Reads a list of competitor pricing URLs from `competitors.yaml`
2. Scrapes each via `Firecrawl.scrape(..., formats=[{"type": "json", "schema": ...}])`
3. Stores the structured result as a timestamped JSON snapshot under `snapshots/`
4. Diffs the latest snapshot against the previous one (tier added, removed, or price changed)
5. Posts the diff to a Discord webhook — silent if nothing changed

```
Scraping 5 pricing pages at 2026-05-11T08:21:14+00:00
  → Firecrawl: https://www.firecrawl.dev/pricing
  → ScrapingBee: https://www.scrapingbee.com/pricing/
  → Apify: https://apify.com/pricing
  → Bright Data: https://brightdata.com/pricing/web-scraper
  → Zyte: https://www.zyte.com/pricing/
Wrote snapshot 2026-05-11T08-21-14+00-00.json

Changes detected:
  ScrapingBee
    ~ 'Freelance' price $49/mo → $59/mo
    + added tier 'Startup' at $99/mo
```

## Why it's useful

- **Sales / RevOps**: get pinged the moment a competitor changes their pricing
- **Product**: build a pricing-history dataset to inform your own tier moves
- **Investing / research**: snapshot pricing across a sector over time

## Install

Requires Python 3.10+.

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/firecrawl-pricing-tracker
cd firecrawl-pricing-tracker
pip install -e .
cp .env.example .env
# fill in FIRECRAWL_API_KEY (get one free at firecrawl.dev) and DISCORD_WEBHOOK_URL
```

## Usage

```bash
# Establish your baseline
python pricing_tracker.py --init

# Subsequent runs: scrape, diff, and notify
python pricing_tracker.py

# Local-only run (no Discord ping)
python pricing_tracker.py --no-notify
```

Schedule it daily with cron, systemd, or GitHub Actions.

### GitHub Actions scheduled run (drop-in)

`.github/workflows/track.yml`:

```yaml
name: track-pricing
on:
  schedule:
    - cron: "0 13 * * *"  # 13:00 UTC daily
  workflow_dispatch:
jobs:
  track:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with: { token: "${{ secrets.GITHUB_TOKEN }}" }
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install -e .
      - run: python pricing_tracker.py
        env:
          FIRECRAWL_API_KEY: ${{ secrets.FIRECRAWL_API_KEY }}
          DISCORD_WEBHOOK_URL: ${{ secrets.DISCORD_WEBHOOK_URL }}
      - name: Commit snapshot
        run: |
          git config user.name "pricing-bot"
          git config user.email "bot@example.com"
          git add snapshots/
          git diff --cached --quiet || git commit -m "snapshot: $(date -Iseconds)"
          git push
```

## Configuration

Edit `competitors.yaml`:

```yaml
competitors:
  - name: Linear
    url: https://linear.app/pricing
  - name: Notion
    url: https://www.notion.so/pricing
```

The LLM-extraction schema (see `pricing_tracker.py`'s `PricingPage`) is intentionally generic so it works across most SaaS pricing layouts. For unusual pages, narrow the schema fields.

## How it works (the Firecrawl bits)

The scrape call uses **JSON output with a Pydantic schema**, so Firecrawl's LLM extraction returns directly-usable structured data — no HTML parsing or regex needed:

```python
class PricingTier(BaseModel):
    name: str
    price: str
    description: str | None = None
    highlights: list[str] = []

class PricingPage(BaseModel):
    product: str
    tiers: list[PricingTier]

result = app.scrape(
    url,
    formats=[{"type": "json", "schema": PricingPage.model_json_schema()}],
    only_main_content=True,
    timeout=120_000,
)
print(result.json)  # already a dict matching PricingPage
```

That's it. Firecrawl handles fetching, rendering JS-heavy pages, stripping nav/footer, and running the extraction — we only define the shape we want.

## License

MIT — see [LICENSE](LICENSE).

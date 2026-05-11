# Bounty Submission Comment — paste on issue #616

> Paste this as a comment on https://github.com/mendableai/firecrawl/issues/616
> Replace `YOUR_GITHUB_USERNAME`, the Loom URL, and your Buy-Me-a-Coffee link.

---

Hi team — submitting an example for the bounty.

**Project**: [firecrawl-pricing-tracker](https://github.com/YOUR_GITHUB_USERNAME/firecrawl-pricing-tracker)

**What it is**: A small Python tool that tracks competitor SaaS pricing changes automatically. Reads a list of pricing URLs, scrapes each with `Firecrawl.scrape(..., formats=[{"type": "json", "schema": ...}])` for clean structured tier data (name, price, description, highlights), snapshots to JSON, diffs against the prior run, and posts changes to Discord.

**Why it's useful**: Sales and revops teams can get pinged the moment a competitor moves pricing. Founders building a pricing-history dataset for sector analysis. Investors tracking SaaS index pricing trends. The diff output is human-readable and the snapshots are git-friendly.

**Firecrawl features demonstrated**:
- LLM-structured extraction with Pydantic schemas (`formats=[{"type": "json", "schema": ...}]`)
- `only_main_content=True` to strip nav/footer noise
- Handling of varied page layouts via a generic `PricingPage` schema that works across 5 different competitors out of the box

**Repo includes**:
- Single-file ~150-LOC Python script (easy to read for newcomers to Firecrawl)
- `pyproject.toml` for `pip install -e .`
- `.env.example`, MIT license
- `competitors.yaml` for non-code configuration
- A drop-in GitHub Actions workflow that runs daily on a cron

**Tutorial-style README**: yes — walks through the schema, the scrape call, and how to schedule it. Section "How it works (the Firecrawl bits)" highlights the exact SDK usage.

**Video demo**: [Loom link here — 90 seconds, shows the scrape, the JSON output, and a real diff]

**Buy-Me-a-Coffee**: [https://www.buymeacoffee.com/YOUR_HANDLE]

**Social post**: [X/Twitter post URL here, optional bonus]

Happy to iterate on anything — let me know if you'd like the schema generalized further, additional output formats (Slack, email), or this productized into the official examples folder structure.

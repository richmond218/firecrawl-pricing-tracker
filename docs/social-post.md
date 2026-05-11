# Social Post Copy

## X / Twitter version (under 280 chars)

> Just built a tiny Python tool that uses Firecrawl's LLM extraction to track competitor SaaS pricing changes automatically.
>
> Scrape pricing pages → structured tiers via Pydantic schema → diff vs yesterday → Discord ping if anything moved.
>
> ~150 LOC, MIT.
>
> [GitHub link]

## LinkedIn version

> Built a small open-source tool over the weekend: an automated competitor SaaS pricing tracker.
>
> The interesting bit is how Firecrawl's structured extraction makes this trivial. Instead of scraping HTML and regexing tier prices, you hand Firecrawl a Pydantic schema describing what pricing data looks like — name, price, description, highlights — and it returns clean JSON ready to diff.
>
> Five competitors scraped in ~30 seconds. Daily cron via GitHub Actions. Discord webhook if anything changed.
>
> Whole thing is ~150 lines of Python, MIT-licensed: [GitHub link]
>
> Useful for: sales/RevOps teams tracking competitive moves, founders building pricing-history datasets, anyone curious how a sector's pricing evolves over time.

## Posting tactics for the $5/$5-per-1k-views bonus
- Post at 10-11 AM ET (peak engagement window for tech)
- Tag @firecrawl_dev on X (they may quote-RT)
- Include a 1-screen screenshot of the diff output in the post (not just text — drives 3-4× engagement)
- Repost on LinkedIn 24 hours after Twitter (different audience)
- After 48 hours, screenshot the view count to submit alongside bounty for the $5/1k-views bonus

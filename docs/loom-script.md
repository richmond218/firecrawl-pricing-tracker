# Loom Script — Firecrawl Pricing Tracker (target: 90 seconds)

> Read aloud while screen-recording. Naturally — don't sound robotic. Pause where indicated. Total: ~90s.

---

**[0:00 — show README on GitHub]**

Hey, I built a small Python tool on top of Firecrawl that tracks competitor SaaS pricing automatically. Whenever a competitor changes a tier price, you get pinged in Discord.

**[0:10 — scroll to "What it does" section]**

The flow is dead simple. It reads a list of pricing URLs, scrapes each one with Firecrawl, but here's the part that makes it nice — instead of scraping raw HTML, it uses Firecrawl's JSON output with a Pydantic schema. So you get structured tier data back, ready to use.

**[0:25 — open pricing_tracker.py, scroll to PricingPage schema]**

The schema is just this. Product name, list of tiers, each tier has a name, price, description, and highlights. That's it. Firecrawl's LLM extraction figures out where those fields are on any pricing page.

**[0:40 — scroll to scrape_one function]**

The actual scrape call is six lines. You pass formats with type JSON and your schema, and you get back already-structured data. No HTML parsing, no regex.

**[0:55 — open terminal, show a real run]**

I'll run it now. It hits five competitors — Firecrawl, ScrapingBee, Apify, Bright Data, Zyte — pulls structured pricing from each. Snapshots to JSON. And then on the next run, it diffs against the previous snapshot.

**[1:15 — show snapshot JSON file, then example diff output]**

If anything changed — a price moved, a new tier appeared, a tier got removed — it shows up here and gets posted to Discord.

**[1:25 — back to README, show GitHub Actions section]**

I also dropped in a GitHub Actions workflow so you can have it run daily for free.

**[1:35 — face on camera, brief]**

Single Python file, around 150 lines, MIT licensed. Link in the description. Thanks Firecrawl.

**[1:42 — end]**

---

## Recording tips
- Use Loom or OBS, full screen at 1080p
- Webcam circle in bottom-right corner (people trust faces)
- Don't read word-for-word — paraphrase to sound natural
- If you flub a line, just keep going — single-take is fine
- Background: clean, quiet room

## Where to upload
- Loom (easiest, gives shareable URL immediately)
- OR YouTube as unlisted video
- Either works for the bounty submission

# reddit-post-generator

**Generate 5 subreddit-native post drafts from your product description. Ships with sub rules baked in.**

Paste your product, your target subreddit, and the pain point you solve.
Get 5 ready-to-post drafts across proven angles: value-first resource,
story post, anti-pattern listicle, AMA, and comparison table.

---

## Why this exists

From r/SideProject (2,300 upvotes):

> "Every launch post I write sounds like an ad. I get 2 upvotes
> and the mods remove it. I have no idea what I am doing wrong."

Reddit drives more organic traffic per post than any other channel for
indie products -- but only if you write like a community member, not a
marketer. The rules differ by subreddit, the tone differs by audience,
and most founders get it wrong.

---

## Quick install

```bash
pip install -r requirements.txt
# Optional: set ANTHROPIC_API_KEY for LLM-powered drafts (Claude Haiku 4.5)
# Without it, falls back to a deterministic template generator
uvicorn app:app --port 8080
# Open http://localhost:8080
```

---

## Features

- 5 distinct post angles per request: value-first-resource, story-of-a-bug-or-mistake,
  anti-pattern-and-fix, AMA-style, comparison-table
- Subreddit rule awareness: promo days, link-in-body bans, karma gates,
  title length limits all encoded in `sub_rules.py`
- LLM mode (Claude Haiku 4.5) when `ANTHROPIC_API_KEY` is set, template
  fallback otherwise -- no API key required to run
- Em-dash sanitization: output is always Reddit-safe
- Word count and per-draft posting notes included in the JSON response
- FastAPI backend, single-page Jinja2 frontend

---

## Supported subreddits (built-in rules)

`r/SideProject`, `r/Entrepreneur`, `r/learnprogramming`, `r/webdev`,
`r/SaaS`, `r/indiehackers`, `r/startups`, `r/MachineLearning` and more.
Add new subs by editing `sub_rules.py`.

---

## API

```
POST /generate
Content-Type: application/json

{
  "product_description": "A tool that tracks employer ghost rates",
  "target_subreddit": "SideProject",
  "audience_pain": "not knowing which companies actually respond to applications"
}
```

Returns a JSON array of 5 draft objects with `angle`, `title`, `body`,
`length_words`, and `posting_notes`.

---

## Comparison

Buffer and Hootsuite schedule social posts -- they do not generate
Reddit-native copy with subreddit rule compliance built in.
This tool is the missing layer between "I have a product" and
"I have a post that will not get removed."

---

## Tests

```bash
pytest tests/ -v
```

---

## License

MIT. See [LICENSE](LICENSE).

---

Built by Manifold. Demand-signal data behind this tool: $1 catalog at https://buy.stripe.com/7sYfZh2h38IBbFvfrf5wI00 -- storefront at https://manifold-storefront.vercel.app

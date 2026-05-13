# Changelog

All notable changes to this project will be documented in this file.

## 0.1.0 (2026-05-12)

### Added
- FastAPI app with `/generate` endpoint (5 post drafts per request)
- 5 post angles: value-first-resource, story-of-a-bug-or-mistake, anti-pattern-and-fix, AMA-style, comparison-table
- Subreddit rule database in `sub_rules.py` (promo days, link restrictions, karma gates)
- LLM mode with Claude Haiku 4.5 when ANTHROPIC_API_KEY is set
- Template fallback when no API key is present
- Em-dash sanitization for Reddit-safe output
- Single-page Jinja2 frontend
- pytest tests covering generation, fallback, and validation

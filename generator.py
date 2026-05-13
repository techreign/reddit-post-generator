"""
Generation logic for Reddit post drafts.

If ANTHROPIC_API_KEY is set, uses Claude Haiku 4.5.
Otherwise falls back to a deterministic template generator.
"""

import json
import os
import re
import textwrap
from typing import Any

from sub_rules import SUB_RULES

ANGLES = [
    "value-first-resource",
    "story-of-a-bug-or-mistake",
    "anti-pattern-and-fix",
    "AMA-style",
    "comparison-table",
]

# ---------------------------------------------------------------------------
# Template fallback
# ---------------------------------------------------------------------------


def _slug(sub: str) -> str:
    return sub.lstrip("r/").lower()


def _rules_block(sub: str) -> str:
    rules = SUB_RULES.get(_slug(sub), {})
    if not rules:
        return "No specific rules encoded for this subreddit. Follow general Reddit etiquette."
    lines = [
        f"- Self-promo allowed: {rules.get('allow_self_promo', 'unknown')}",
        f"- Promo day restriction: {rules.get('promo_day') or 'none'}",
        f"- Links in body: {rules.get('allowed_link_in_body', 'unknown')}",
        f"- Links in comment: {rules.get('allowed_link_in_comment', 'unknown')}",
        f"- Max title length: {rules.get('max_title_len', 300)} chars",
        f"- Low-karma penalty: {rules.get('low_karma_penalty', False)}",
        f"- Notes: {rules.get('notes', '')}",
    ]
    return "\n".join(lines)


def _word_count(text: str) -> int:
    return len(text.split())


def _strip_em_dashes(text: str) -> str:
    return text.replace("—", " - ").replace("–", "-")


def _template_drafts(
    product_description: str,
    target_subreddit: str,
    audience_pain: str,
) -> list[dict[str, Any]]:
    sub = _slug(target_subreddit)
    rules = SUB_RULES.get(sub, {})
    max_title = rules.get("max_title_len", 200)
    link_note = (
        "Put any product link in your first comment, not in the post body."
        if not rules.get("allowed_link_in_body", True)
        else "You can include your product link in the post body."
    )
    promo_note = (
        f"Post only on {rules['promo_day']}s for self-promo."
        if rules.get("promo_day")
        else "No day restriction for posting."
    )
    karma_note = (
        "This sub shadow-removes new accounts. Build karma before posting."
        if rules.get("low_karma_penalty")
        else "No notable karma gate on this sub."
    )
    base_notes = f"{link_note} {promo_note} {karma_note}"

    drafts = []

    # 1. value-first-resource
    title_1 = f"Everything I learned about {audience_pain} (so you don't have to)"[
        :max_title
    ]
    body_1 = textwrap.dedent(f"""\
        I spent the last few months dealing with {audience_pain} while building {product_description}.

        Here is what actually worked:

        1. Define the problem tightly before writing any code.
        2. Talk to 10 users before building features.
        3. Ship something embarrassingly small, then iterate.

        The biggest mistake I made was assuming I knew what users wanted. Turns out, {audience_pain}
        is more nuanced than it looks.

        Happy to answer any questions in the comments.
    """)
    body_1 = _strip_em_dashes(body_1)
    drafts.append(
        {
            "angle": "value-first-resource",
            "title": _strip_em_dashes(title_1),
            "body": body_1,
            "length_words": _word_count(body_1),
            "posting_notes": f"Lead with value, not a pitch. {base_notes}",
        }
    )

    # 2. story-of-a-bug-or-mistake
    title_2 = (
        f"I almost killed my product because of this mistake with {audience_pain}"[
            :max_title
        ]
    )
    body_2 = textwrap.dedent(f"""\
        True story from building {product_description}.

        We had just launched to our first 50 users. Everything looked fine.
        Then we noticed {audience_pain} was silently breaking our core flow.

        The bug: we assumed users would [do X]. They did not.

        The fix: [Y approach]. Within a week, retention improved noticeably.

        Lesson: never skip user testing on the thing that matters most to your
        core value proposition. The obvious path is rarely the one users take.

        What is the worst launch mistake you have made? Curious to hear other stories.
    """)
    body_2 = _strip_em_dashes(body_2)
    drafts.append(
        {
            "angle": "story-of-a-bug-or-mistake",
            "title": _strip_em_dashes(title_2),
            "body": body_2,
            "length_words": _word_count(body_2),
            "posting_notes": f"Story posts earn comments. End with a question to prompt engagement. {base_notes}",
        }
    )

    # 3. anti-pattern-and-fix
    title_3 = f"Stop doing this if you are struggling with {audience_pain}"[:max_title]
    body_3 = textwrap.dedent(f"""\
        After talking to dozens of founders dealing with {audience_pain},
        I keep seeing the same three anti-patterns:

        Anti-pattern 1: Building before validating.
        Why it fails: You end up with a product nobody asked for.
        Fix: Run 5 user interviews before writing a single line of code.

        Anti-pattern 2: Over-engineering the solution.
        Why it fails: You spend 3 months on infra nobody cares about yet.
        Fix: Start with the ugliest thing that works.

        Anti-pattern 3: Ignoring the feedback loop.
        Why it fails: You iterate blind.
        Fix: Instrument everything from day one, even with free tools.

        These came from building {product_description} and from watching other founders
        in this community make the same mistakes.

        Which of these have you run into?
    """)
    body_3 = _strip_em_dashes(body_3)
    drafts.append(
        {
            "angle": "anti-pattern-and-fix",
            "title": _strip_em_dashes(title_3),
            "body": body_3,
            "length_words": _word_count(body_3),
            "posting_notes": f"Listicle format drives saves and shares. Number your points. {base_notes}",
        }
    )

    # 4. AMA-style
    title_4 = f"I spent 6 months fixing {audience_pain} for founders. AMA."[:max_title]
    body_4 = textwrap.dedent(f"""\
        Background: I built {product_description} after dealing with {audience_pain}
        myself and watching others struggle with the same thing.

        Along the way I:
        - Talked to 80+ founders
        - Tried 12 different approaches before landing on something that works
        - Made every mistake in the book (and a few new ones)

        I have a decent read on what works, what does not, and what the common blind spots are.

        Ask me anything about {audience_pain}, building in this space, or the
        decisions I made along the way. No question is too basic.
    """)
    body_4 = _strip_em_dashes(body_4)
    drafts.append(
        {
            "angle": "AMA-style",
            "title": _strip_em_dashes(title_4),
            "body": body_4,
            "length_words": _word_count(body_4),
            "posting_notes": f"AMA posts require you to be actively present for 2-4 hours after posting. Check sub rules on AMA flair. {base_notes}",
        }
    )

    # 5. comparison-table
    title_5 = f"How different tools handle {audience_pain} (honest comparison)"[
        :max_title
    ]
    body_5 = textwrap.dedent(f"""\
        I compared the main ways to tackle {audience_pain} while building {product_description}.
        Here is what I found:

        | Approach      | Pros                        | Cons                          | Best for        |
        |---------------|-----------------------------|-------------------------------|-----------------|
        | DIY scripting | Free, full control          | Time-consuming, brittle       | Developers      |
        | Tool A        | Fast setup                  | Limited customization         | Early stage     |
        | Tool B        | Great UI                    | Expensive at scale            | Funded teams    |
        | Your approach | [describe your key benefit] | [honest limitation]           | [ideal user]    |

        My take: most founders over-buy features they will not use for 12 months.
        Start with the simplest solution, upgrade when you have actual constraints.

        What has worked for you when dealing with {audience_pain}?
    """)
    body_5 = _strip_em_dashes(body_5)
    drafts.append(
        {
            "angle": "comparison-table",
            "title": _strip_em_dashes(title_5),
            "body": body_5,
            "length_words": _word_count(body_5),
            "posting_notes": f"Tables render in new Reddit. Comparison posts attract high-intent readers. {base_notes}",
        }
    )

    return drafts


# ---------------------------------------------------------------------------
# LLM path
# ---------------------------------------------------------------------------

_SYSTEM_PROMPT = """\
You are an expert at writing Reddit posts that are genuinely helpful, drive engagement,
and respect each subreddit's culture and rules. You never use em dashes (replace with
a regular hyphen or rewrite the sentence). You write in a direct, conversational tone.
You never sound like a marketer. You never use ALL CAPS for emphasis.

When given subreddit rules, you MUST follow them strictly:
- If links in body are forbidden, do not include any URLs in post bodies.
- If self-promo requires a specific day, note that in posting_notes.
- Keep titles within the stated max_title_len character limit.
- Avoid all forbidden_patterns listed for the subreddit.

Output ONLY valid JSON - a list of exactly 5 objects, each with these keys:
  angle (string), title (string), body (string), length_words (integer), posting_notes (string)

The 5 angles must be exactly: value-first-resource, story-of-a-bug-or-mistake,
anti-pattern-and-fix, AMA-style, comparison-table - in that order.
"""


def _llm_drafts(
    product_description: str,
    target_subreddit: str,
    audience_pain: str,
) -> list[dict[str, Any]]:
    import anthropic  # imported here so tests can mock without patching module-level

    sub = _slug(target_subreddit)
    rules_text = _rules_block(target_subreddit)

    user_prompt = f"""\
Product: {product_description}
Target subreddit: r/{sub}
Audience pain point: {audience_pain}

Subreddit rules:
{rules_text}

Generate 5 Reddit post drafts (one per angle). Each post should feel native to r/{sub}.
Return only the JSON array - no markdown, no explanation, no code fences.
"""

    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4096,
        system=_SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
        temperature=0.7,
    )

    raw = response.content[0].text.strip()
    # Strip markdown code fences if model wraps anyway
    raw = re.sub(r"^```(?:json)?\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    drafts = json.loads(raw)

    # Sanitize: strip em dashes the model may have snuck in
    for draft in drafts:
        for key in ("title", "body", "posting_notes"):
            if isinstance(draft.get(key), str):
                draft[key] = _strip_em_dashes(draft[key])
        # Recompute length_words from actual body
        if "body" in draft:
            draft["length_words"] = _word_count(draft["body"])

    return drafts


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------


def generate_drafts(
    product_description: str,
    target_subreddit: str,
    audience_pain: str,
) -> list[dict[str, Any]]:
    """Return 5 post drafts. Uses LLM if API key available, else templates."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return _llm_drafts(product_description, target_subreddit, audience_pain)
        except Exception:
            # Fall back to templates on any LLM error
            pass
    return _template_drafts(product_description, target_subreddit, audience_pain)

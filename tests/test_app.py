"""
Tests for Reddit Post Generator MVP.

All tests run without an ANTHROPIC_API_KEY (template mode only).
No outbound network calls are made.
"""

import os
import sys
from pathlib import Path


# Ensure project root is on path so imports work from test runner
PROJECT_ROOT = str(Path(__file__).parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Force template mode for all tests - no LLM calls
os.environ.pop("ANTHROPIC_API_KEY", None)


# ---------------------------------------------------------------------------
# sub_rules tests
# ---------------------------------------------------------------------------

from sub_rules import SUB_RULES  # noqa: E402


def test_sub_rules_minimum_count():
    """sub_rules must have at least 30 entries."""
    assert len(SUB_RULES) >= 30, f"Only {len(SUB_RULES)} subs encoded, need >= 30"


def test_required_subs_present():
    """Five specific subs must be present."""
    required = {"saas", "indiehackers", "vibecoding", "localllama", "personalfinance"}
    missing = required - set(SUB_RULES.keys())
    assert not missing, f"Missing subreddits: {missing}"


def test_sub_rules_schema():
    """Every sub entry has the required keys with correct types."""
    required_keys = {
        "allowed_link_in_body": bool,
        "allowed_link_in_comment": bool,
        "max_title_len": int,
        "min_title_len": int,
        "allow_self_promo": bool,
        "forbidden_patterns": list,
        "low_karma_penalty": bool,
        "notes": str,
    }
    for sub, rules in SUB_RULES.items():
        for key, expected_type in required_keys.items():
            assert key in rules, f"r/{sub} missing key '{key}'"
            assert isinstance(rules[key], expected_type), (
                f"r/{sub}['{key}'] should be {expected_type.__name__}, "
                f"got {type(rules[key]).__name__}"
            )


def test_title_len_sanity():
    """max_title_len must be between 50 and 300 for all subs."""
    for sub, rules in SUB_RULES.items():
        assert 50 <= rules["max_title_len"] <= 300, (
            f"r/{sub} max_title_len={rules['max_title_len']} out of sane range"
        )


# ---------------------------------------------------------------------------
# generator tests (template mode)
# ---------------------------------------------------------------------------

from generator import generate_drafts, ANGLES  # noqa: E402


SAMPLE_PAYLOAD = {
    "product_description": "A tool that generates Reddit posts respecting sub rules",
    "target_subreddit": "indiehackers",
    "audience_pain": "Founders spam Reddit and get banned",
}


def test_generate_returns_five_drafts():
    drafts = generate_drafts(**SAMPLE_PAYLOAD)
    assert len(drafts) == 5, f"Expected 5 drafts, got {len(drafts)}"


def test_generate_draft_keys():
    """Each draft must have all required keys."""
    required = {"angle", "title", "body", "length_words", "posting_notes"}
    drafts = generate_drafts(**SAMPLE_PAYLOAD)
    for i, d in enumerate(drafts):
        missing = required - set(d.keys())
        assert not missing, f"Draft {i} missing keys: {missing}"


def test_generate_angles_match():
    """The 5 angles must match the defined ANGLES list."""
    drafts = generate_drafts(**SAMPLE_PAYLOAD)
    returned_angles = [d["angle"] for d in drafts]
    assert returned_angles == ANGLES, (
        f"Angle mismatch.\nExpected: {ANGLES}\nGot:      {returned_angles}"
    )


def test_no_em_dashes_in_output():
    """Generated content must not contain em dashes (house rule)."""
    drafts = generate_drafts(**SAMPLE_PAYLOAD)
    for d in drafts:
        for field in ("title", "body", "posting_notes"):
            text = d.get(field, "")
            assert "—" not in text, (
                f"Draft '{d['angle']}' field '{field}' contains an em dash"
            )
            assert "–" not in text, (
                f"Draft '{d['angle']}' field '{field}' contains an en dash"
            )


def test_title_respects_max_length_for_known_sub():
    """Titles must not exceed max_title_len for a known sub."""
    payload = {**SAMPLE_PAYLOAD, "target_subreddit": "indiehackers"}
    drafts = generate_drafts(**payload)
    max_len = SUB_RULES["indiehackers"]["max_title_len"]
    for d in drafts:
        assert len(d["title"]) <= max_len, (
            f"Title too long for r/indiehackers ({len(d['title'])} > {max_len}): "
            f"{d['title']}"
        )


def test_word_count_is_positive():
    """length_words must be a positive integer."""
    drafts = generate_drafts(**SAMPLE_PAYLOAD)
    for d in drafts:
        assert isinstance(d["length_words"], int), "length_words must be int"
        assert d["length_words"] > 0, "length_words must be positive"


def test_generate_with_unknown_sub():
    """Generator should not crash for a subreddit not in SUB_RULES."""
    payload = {**SAMPLE_PAYLOAD, "target_subreddit": "some_obscure_sub_xyz"}
    drafts = generate_drafts(**payload)
    assert len(drafts) == 5


def test_generate_saas_sub():
    payload = {**SAMPLE_PAYLOAD, "target_subreddit": "SaaS"}
    drafts = generate_drafts(**payload)
    assert len(drafts) == 5


def test_generate_localllama_sub():
    payload = {**SAMPLE_PAYLOAD, "target_subreddit": "LocalLLaMA"}
    drafts = generate_drafts(**payload)
    assert len(drafts) == 5


def test_generate_personalfinance_sub():
    payload = {**SAMPLE_PAYLOAD, "target_subreddit": "personalfinance"}
    drafts = generate_drafts(**payload)
    assert len(drafts) == 5


# ---------------------------------------------------------------------------
# API endpoint tests
# ---------------------------------------------------------------------------

from fastapi.testclient import TestClient  # noqa: E402
from app import app  # noqa: E402

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_index_returns_html():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    assert "reddit-post-gen" in resp.text.lower()


def test_generate_endpoint_returns_five_drafts():
    resp = client.post(
        "/generate",
        json={
            "product_description": "An AI tool that writes rule-aware Reddit posts",
            "target_subreddit": "indiehackers",
            "audience_pain": "Founders get banned for self-promo",
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "drafts" in data
    assert len(data["drafts"]) == 5


def test_generate_endpoint_draft_structure():
    resp = client.post(
        "/generate",
        json={
            "product_description": "A SaaS analytics tool for content creators",
            "target_subreddit": "SaaS",
            "audience_pain": "No visibility into which content drives signups",
        },
    )
    assert resp.status_code == 200
    drafts = resp.json()["drafts"]
    for d in drafts:
        assert "angle" in d
        assert "title" in d
        assert "body" in d
        assert "length_words" in d
        assert "posting_notes" in d


def test_generate_endpoint_validation_missing_field():
    resp = client.post(
        "/generate",
        json={
            "product_description": "Something",
            # missing target_subreddit and audience_pain
        },
    )
    assert resp.status_code == 422


def test_generate_endpoint_validation_too_short():
    resp = client.post(
        "/generate",
        json={
            "product_description": "short",  # < 10 chars
            "target_subreddit": "SaaS",
            "audience_pain": "some pain",
        },
    )
    assert resp.status_code == 422


def test_generate_strips_r_prefix():
    """target_subreddit with r/ prefix should still work."""
    resp = client.post(
        "/generate",
        json={
            "product_description": "An AI tool that writes rule-aware Reddit posts for founders",
            "target_subreddit": "r/indiehackers",
            "audience_pain": "Founders get banned for spamming subreddits",
        },
    )
    assert resp.status_code == 200
    assert len(resp.json()["drafts"]) == 5

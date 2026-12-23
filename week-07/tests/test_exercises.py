"""Tests for Week 7 Live Session exercises (Demos 1, 2, and 3)."""

from __future__ import annotations

import pytest

from exercises.demo1_smallest_request import send_smallest_request
from exercises.demo2_system_prompts import run_conversation
from exercises.demo3_structured_outputs import Triage, triage_ticket_structured


def test_demo1_smallest_request_mock() -> None:
    res = send_smallest_request(prompt="What is a token?", use_mock=True)
    assert res.stop_reason == "end_turn"
    assert res.input_tokens > 0
    assert res.output_tokens > 0
    assert "token" in res.text.lower()


def test_demo1_requires_api_key_in_live_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="ANTHROPIC_API_KEY"):
        send_smallest_request(use_mock=False)


def test_demo2_conversation_and_truncation() -> None:
    messages = [{"role": "user", "content": "My invoice charged me twice."}]
    normal = run_conversation(messages, max_tokens=200, use_mock=True)
    assert normal.stop_reason == "end_turn"
    assert normal.truncated is False

    truncated = run_conversation(messages, max_tokens=10, use_mock=True)
    assert truncated.stop_reason == "max_tokens"
    assert truncated.truncated is True


def test_demo3_structured_triage_validation() -> None:
    triage = triage_ticket_structured(
        "URGENT: Production API returning 500 errors on checkout!", use_mock=True
    )
    assert isinstance(triage, Triage)
    assert triage.category == "bug"
    assert triage.urgency == "high"
    assert len(triage.summary) >= 5

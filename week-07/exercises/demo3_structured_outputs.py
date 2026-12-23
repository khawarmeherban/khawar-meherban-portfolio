"""Week 7 — Live Session Demo 3: Structured Outputs with Pydantic (`triage_v2` pattern).

Demonstrates:
- Defining a strict Pydantic schema (`Triage`) with Literal constraints.
- Using `client.messages.parse(..., output_format=Triage)` to get a validated Pydantic instance.
- Avoiding fragile regex/string parsing of free-form LLM text.
"""

from __future__ import annotations

import argparse
import os
from typing import Any, Literal

from pydantic import BaseModel, Field


class Triage(BaseModel):
    category: Literal["billing", "bug", "account", "feature_request", "other"]
    urgency: Literal["low", "medium", "high"]
    summary: str = Field(min_length=5, max_length=300)


SYSTEM_PROMPT = """You are a customer support triage classifier.
Classify the incoming support ticket into:
- category: one of billing, bug, account, feature_request, other
- urgency: low, medium, or high
- summary: a concise one-sentence summary of the customer's issue."""


def _mock_parse(ticket_text: str) -> Triage:
    lower = ticket_text.lower()
    if any(w in lower for w in ("invoice", "charged", "refund", "payment", "billing")):
        category: Literal["billing", "bug", "account", "feature_request", "other"] = "billing"
    elif any(w in lower for w in ("crash", "500", "error", "broken", "bug", "outage")):
        category = "bug"
    elif any(w in lower for w in ("password", "login", "2fa", "locked", "sso", "account")):
        category = "account"
    elif any(w in lower for w in ("feature", "dark mode", "export", "request", "roadmap")):
        category = "feature_request"
    else:
        category = "other"

    if any(w in lower for w in ("urgent", "outage", "down", "immediately", "twice", "locked")):
        urgency: Literal["low", "medium", "high"] = "high"
    elif any(w in lower for w in ("soon", "error", "broken", "cannot", "can't")):
        urgency = "medium"
    else:
        urgency = "low"

    snippet = " ".join(ticket_text.strip().split())[:140]
    return Triage(category=category, urgency=urgency, summary=f"Customer reports: {snippet}")


def triage_ticket_structured(
    ticket_text: str,
    model: str = "claude-sonnet-4-20250514",
    use_mock: bool = False,
) -> Triage:
    """Return a Pydantic-validated Triage instance from a raw ticket."""
    if use_mock:
        return _mock_parse(ticket_text)

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it in your shell or pass --mock to run offline."
        )

    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    response: Any = client.messages.parse(
        model=model,
        max_tokens=1024,
        output_format=Triage,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": ticket_text}],
    )
    if response.parsed_output is None:
        raise RuntimeError(
            f"Model did not return structured output (stop_reason={response.stop_reason})."
        )
    return response.parsed_output


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 7 Demo 3: Structured Outputs with Pydantic")
    parser.add_argument(
        "--ticket",
        default="URGENT: Production API returning 500 errors on checkout since 9am UTC!",
        help="Raw customer support ticket text",
    )
    parser.add_argument("--mock", action="store_true", help="Use deterministic offline mock")
    args = parser.parse_args()

    triage = triage_ticket_structured(args.ticket, use_mock=args.mock)
    print(triage.model_dump_json(indent=2))


if __name__ == "__main__":
    main()

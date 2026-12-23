"""Week 7 — Live Session Demo 2: System Prompts, Conversation Roles, and Iteration.

Demonstrates:
- Separating instructions (`system`) from user data (`messages`).
- Multi-turn conversation state (stateless API requires sending prior messages).
- Observing `max_tokens` truncation (`stop_reason == "max_tokens"`).
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import Any


SYSTEM_PROMPT = (
    "You are a concise, accurate customer support assistant for a B2B SaaS platform. "
    "Respond in at most 2 bullet points. Never promise refunds without billing verification."
)


@dataclass(frozen=True)
class ConversationTurnResult:
    reply: str
    stop_reason: str
    input_tokens: int
    output_tokens: int
    truncated: bool


def run_conversation(
    messages: list[dict[str, str]],
    system_prompt: str = SYSTEM_PROMPT,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 300,
    use_mock: bool = False,
) -> ConversationTurnResult:
    """Send a multi-turn conversation with a system prompt."""
    if not messages or messages[-1]["role"] != "user":
        raise ValueError("Conversation must end with a 'user' message.")

    if use_mock:
        last_user = messages[-1]["content"]
        full_reply = (
            f"- Acknowledged your request regarding: {last_user[:80]}.\n"
            "- Our support team will verify your account details and follow up shortly."
        )
        # Simulate max_tokens truncation if max_tokens is intentionally tiny
        if max_tokens < 20:
            truncated_reply = full_reply[: max_tokens * 3]
            return ConversationTurnResult(
                reply=truncated_reply,
                stop_reason="max_tokens",
                input_tokens=45,
                output_tokens=max_tokens,
                truncated=True,
            )
        return ConversationTurnResult(
            reply=full_reply,
            stop_reason="end_turn",
            input_tokens=sum(len(m["content"].split()) for m in messages) * 2 + 25,
            output_tokens=len(full_reply.split()) * 2,
            truncated=False,
        )

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Export it in your shell or pass --mock to run offline."
        )

    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    response: Any = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system_prompt,
        messages=messages,
    )
    text = "\n".join(
        b.text for b in response.content if getattr(b, "type", None) == "text"
    ).strip()
    stop_reason = response.stop_reason or "unknown"
    return ConversationTurnResult(
        reply=text,
        stop_reason=stop_reason,
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        truncated=(stop_reason == "max_tokens"),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 7 Demo 2: System prompts & multi-turn roles")
    parser.add_argument("--max-tokens", type=int, default=300)
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()

    conversation = [
        {"role": "user", "content": "Hi, my invoice #4421 charged me twice this month."},
        {
            "role": "assistant",
            "content": "- I have flagged invoice #4421 for billing review.\n- Could you confirm the last 4 digits of the card used?",
        },
        {"role": "user", "content": "Card ends in 8842. Can you also cancel my extra seat?"},
    ]

    result = run_conversation(conversation, max_tokens=args.max_tokens, use_mock=args.mock)
    print(f"Stop reason: {result.stop_reason} (truncated={result.truncated})")
    print(f"Tokens:      in={result.input_tokens}, out={result.output_tokens}")
    print("-" * 60)
    print(result.reply)


if __name__ == "__main__":
    main()

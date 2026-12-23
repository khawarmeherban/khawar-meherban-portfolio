"""Week 7 — Live Session Demo 1: The Smallest Useful LLM Request.

Demonstrates:
- Loading ANTHROPIC_API_KEY safely from environment variables (never hardcoded).
- Sending a minimal Messages API request (`client.messages.create`).
- Inspecting response text, token usage, and stop_reason.
- Supporting `--mock` mode so the exercise can be run and tested without a live API key.
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import Any


DEFAULT_MODEL = "claude-sonnet-4-20250514"
DEFAULT_PROMPT = "In two sentences, explain what an LLM token is and why it matters for API cost."


@dataclass(frozen=True)
class SimpleLLMResponse:
    model: str
    text: str
    input_tokens: int
    output_tokens: int
    stop_reason: str


def send_smallest_request(
    prompt: str = DEFAULT_PROMPT,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 256,
    use_mock: bool = False,
) -> SimpleLLMResponse:
    """Send a minimal single-turn request to Anthropic's Messages API."""
    if use_mock:
        reply = (
            "A token is a chunk of text (roughly 3–4 characters in English) that an LLM "
            "reads and generates one at a time. API providers bill per input and output token "
            "and enforce context window limits in tokens, so token count directly drives cost."
        )
        return SimpleLLMResponse(
            model=f"{model} (mock)",
            text=reply,
            input_tokens=max(1, len(prompt.split()) * 2),
            output_tokens=max(1, len(reply.split()) * 2),
            stop_reason="end_turn",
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
        messages=[{"role": "user", "content": prompt}],
    )
    text_blocks = [
        block.text for block in response.content if getattr(block, "type", None) == "text"
    ]
    return SimpleLLMResponse(
        model=response.model,
        text="\n".join(text_blocks).strip(),
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        stop_reason=response.stop_reason or "unknown",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Week 7 Demo 1: Smallest useful LLM request")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="User prompt to send")
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Anthropic model ID")
    parser.add_argument("--max-tokens", type=int, default=256, help="Maximum output tokens")
    parser.add_argument("--mock", action="store_true", help="Run with deterministic offline mock")
    args = parser.parse_args()

    result = send_smallest_request(
        prompt=args.prompt,
        model=args.model,
        max_tokens=args.max_tokens,
        use_mock=args.mock,
    )
    print(f"Model:         {result.model}")
    print(f"Stop reason:   {result.stop_reason}")
    print(f"Token usage:   input={result.input_tokens}, output={result.output_tokens}")
    print("-" * 60)
    print(result.text)


if __name__ == "__main__":
    main()

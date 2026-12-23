"""Resilient LLM client wrapper for Week 7 Support Ticket Triage.

Handles:
- Environment-only ANTHROPIC_API_KEY loading.
- Structured outputs via `client.messages.parse(..., output_format=TriageSchema)`.
- Bounded retries with exponential backoff on rate limits & transient timeouts.
- Explicit detection of `stop_reason == "max_tokens"` (truncation) and `"refusal"`.
- Deterministic offline mock provider for testing and demos without a live API key.
"""

from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Callable, Protocol

from pydantic import ValidationError

from ticket_triage.config import TriageConfig, approximate_token_count
from ticket_triage.models import Category, TicketInput, TokenUsage, TriageSchema, Urgency


class TriageClientError(Exception):
    """Base error for LLM triage client failures."""


class MissingAPIKeyError(TriageClientError):
    """Raised when ANTHROPIC_API_KEY is missing in live mode."""


class RateLimitExceededError(TriageClientError):
    """Raised when retries are exhausted after HTTP 429 rate-limit responses."""


class RequestTimeoutError(TriageClientError):
    """Raised when retries are exhausted after request timeouts."""


class OutputTruncatedError(TriageClientError):
    """Raised when model hits max_tokens before finishing structured output."""


class ModelRefusalError(TriageClientError):
    """Raised when the model refuses to process the ticket."""


class SchemaValidationError(TriageClientError):
    """Raised when model output fails Pydantic schema validation."""


@dataclass(frozen=True)
class RawLLMResult:
    parsed: TriageSchema
    model: str
    stop_reason: str
    usage: TokenUsage


class TriageProvider(Protocol):
    """Protocol implemented by both Anthropic and Mock providers."""

    def classify(self, ticket: TicketInput, config: TriageConfig) -> RawLLMResult: ...


class MockTriageProvider:
    """Deterministic offline classifier for testing and local CLI runs without an API key."""

    def classify(self, ticket: TicketInput, config: TriageConfig) -> RawLLMResult:
        text = f"{ticket.subject} {ticket.body}".lower()

        if "simulate_refusal" in text:
            raise ModelRefusalError("Model refused to classify ticket (stop_reason=refusal).")
        if "simulate_truncation" in text:
            raise OutputTruncatedError(
                f"Output truncated at max_tokens={config.max_tokens} (stop_reason=max_tokens)."
            )

        category: Category
        action: str
        if any(k in text for k in ("invoice", "charged", "refund", "billing", "payment", "card")):
            category = "billing"
            action = "Verify ledger transaction and issue refund/credit memo if duplicated."
        elif any(k in text for k in ("500", "outage", "crash", "error", "bug", "timeout", "broken")):
            category = "bug"
            action = "Capture request IDs/logs and escalate to engineering on-call."
        elif any(k in text for k in ("login", "sso", "2fa", "locked", "password", "account", "saml")):
            category = "account"
            action = "Verify identity, inspect SSO/2FA audit logs, and unlock account."
        elif any(k in text for k in ("feature", "export", "csv", "roadmap", "dark mode", "suggestion")):
            category = "feature_request"
            action = "Log customer request in product feedback tracker with account tier."
        else:
            category = "other"
            action = "Send relevant documentation link and follow up in general support queue."

        urgency: Urgency
        if any(k in text for k in ("outage", "urgent", "twice", "down", "locked", "cannot complete")):
            urgency = "high"
        elif any(k in text for k in ("error", "broken", "intermittent", "fail", "cannot", "can't")):
            urgency = "medium"
        else:
            urgency = "low"

        # Enterprise customers get bumped from low -> medium for bugs/billing
        if ticket.customer_tier == "enterprise" and urgency == "low" and category in {"billing", "bug"}:
            urgency = "medium"

        summary_src = ticket.subject.strip() or " ".join(ticket.body.strip().split())
        summary = f"[{ticket.customer_tier.upper()}] {summary_src[:200]}"
        if len(summary) < 5:
            summary = f"Support inquiry for ticket {ticket.id}"

        parsed = TriageSchema(
            category=category,
            urgency=urgency,
            summary=summary,
            confidence=0.92 if category != "other" else 0.78,
            suggested_action=action,
        )

        input_tokens = approximate_token_count(config.system_prompt + "\n" + ticket.to_prompt_text())
        output_tokens = approximate_token_count(parsed.model_dump_json())

        return RawLLMResult(
            parsed=parsed,
            model=config.model,
            stop_reason="end_turn",
            usage=TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens),
        )


class AnthropicTriageProvider:
    """Production Anthropic Messages API provider with retries, timeouts, and strict parsing."""

    def __init__(
        self,
        api_key: str | None = None,
        client: Any | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
    ) -> None:
        self._api_key = api_key if api_key is not None else os.getenv("ANTHROPIC_API_KEY")
        self._client = client
        self._sleep = sleep_fn

    def _get_client(self, timeout_seconds: float) -> Any:
        if self._client is not None:
            return self._client
        if not self._api_key:
            raise MissingAPIKeyError(
                "ANTHROPIC_API_KEY environment variable is required for live Anthropic calls."
            )
        import anthropic

        self._client = anthropic.Anthropic(
            api_key=self._api_key,
            timeout=timeout_seconds,
            max_retries=0,  # We manage bounded retries explicitly below
        )
        return self._client

    def classify(self, ticket: TicketInput, config: TriageConfig) -> RawLLMResult:
        client = self._get_client(config.timeout_seconds)
        attempts = config.max_retries + 1
        last_error: Exception | None = None

        for attempt in range(attempts):
            try:
                response = client.messages.parse(
                    model=config.model,
                    max_tokens=config.max_tokens,
                    output_format=TriageSchema,
                    system=config.system_prompt,
                    messages=[{"role": "user", "content": ticket.to_prompt_text()}],
                )
                return self._validate_response(response, config)
            except (OutputTruncatedError, ModelRefusalError, SchemaValidationError):
                raise
            except Exception as exc:
                last_error = exc
                exc_name = type(exc).__name__
                is_rate_limit = exc_name == "RateLimitError" or getattr(exc, "status_code", None) == 429
                is_timeout = exc_name in {"APITimeoutError", "TimeoutError"}
                is_transient = is_rate_limit or is_timeout or exc_name in {
                    "APIConnectionError",
                    "InternalServerError",
                }

                if not is_transient or attempt == attempts - 1:
                    if is_rate_limit:
                        raise RateLimitExceededError(
                            f"Rate limit exceeded after {attempts} attempts: {exc}"
                        ) from exc
                    if is_timeout:
                        raise RequestTimeoutError(
                            f"Request timed out after {attempts} attempts: {exc}"
                        ) from exc
                    raise TriageClientError(f"LLM API call failed: {exc}") from exc

                delay = config.base_backoff_seconds * (2**attempt)
                self._sleep(delay)

        raise TriageClientError(f"Unexpected retry termination: {last_error}")

    @staticmethod
    def _validate_response(response: Any, config: TriageConfig) -> RawLLMResult:
        stop_reason = getattr(response, "stop_reason", None) or "unknown"
        if stop_reason == "max_tokens":
            raise OutputTruncatedError(
                f"LLM response truncated at max_tokens={config.max_tokens}."
            )
        if stop_reason == "refusal":
            raise ModelRefusalError("LLM refused to triage this ticket.")

        parsed_output = getattr(response, "parsed_output", None)
        if parsed_output is None:
            raise SchemaValidationError("LLM response contained no parsed_output.")

        try:
            if isinstance(parsed_output, TriageSchema):
                parsed = parsed_output
            else:
                parsed = TriageSchema.model_validate(parsed_output)
        except ValidationError as exc:
            raise SchemaValidationError(f"Invalid triage schema from LLM: {exc}") from exc

        usage_obj = getattr(response, "usage", None)
        input_tokens = int(getattr(usage_obj, "input_tokens", 0))
        output_tokens = int(getattr(usage_obj, "output_tokens", 0))
        model_name = getattr(response, "model", config.model) or config.model

        return RawLLMResult(
            parsed=parsed,
            model=model_name,
            stop_reason=stop_reason,
            usage=TokenUsage(input_tokens=input_tokens, output_tokens=output_tokens),
        )

"""YAML configuration loader and token cost calculator."""

from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field

from ticket_triage.models import CostEstimate


DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "triage_config.yaml"


class ModelPricing(BaseModel):
    input_per_million: float = Field(ge=0.0)
    output_per_million: float = Field(ge=0.0)


class TriageConfig(BaseModel):
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = Field(default=1024, gt=0)
    timeout_seconds: float = Field(default=30.0, gt=0.0)
    max_retries: int = Field(default=3, ge=0)
    base_backoff_seconds: float = Field(default=0.5, ge=0.0)
    pricing: dict[str, ModelPricing] = Field(
        default_factory=lambda: {
            "claude-sonnet-4-20250514": ModelPricing(
                input_per_million=3.00, output_per_million=15.00
            )
        }
    )
    routing_queues: dict[str, str] = Field(
        default_factory=lambda: {
            "billing": "billing-ops",
            "bug": "engineering-oncall",
            "account": "identity-support",
            "feature_request": "product-feedback",
            "other": "general-support",
        }
    )
    sla_hours: dict[str, int] = Field(
        default_factory=lambda: {"high": 1, "medium": 8, "low": 48}
    )
    system_prompt: str = (
        "You are a customer support triage classifier. Return structured JSON with "
        "category, urgency, summary, confidence, and suggested_action."
    )


def load_config(path: str | Path | None = None) -> TriageConfig:
    """Load and validate triage configuration from a YAML file."""
    config_path = Path(path) if path else DEFAULT_CONFIG_PATH
    if not config_path.exists():
        return TriageConfig()
    raw = yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}
    return TriageConfig.model_validate(raw)


def estimate_cost(
    input_tokens: int,
    output_tokens: int,
    model: str,
    config: TriageConfig | None = None,
) -> CostEstimate:
    """Estimate USD cost for an LLM request based on configured per-million token rates."""
    cfg = config or TriageConfig()
    pricing = cfg.pricing.get(model)
    if pricing is None:
        # Fall back to first configured model pricing or Sonnet defaults
        pricing = next(
            iter(cfg.pricing.values()),
            ModelPricing(input_per_million=3.00, output_per_million=15.00),
        )
    input_cost = round((input_tokens / 1_000_000) * pricing.input_per_million, 6)
    output_cost = round((output_tokens / 1_000_000) * pricing.output_per_million, 6)
    return CostEstimate(
        model=model,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        input_cost_usd=input_cost,
        output_cost_usd=output_cost,
        total_cost_usd=round(input_cost + output_cost, 6),
    )


def approximate_token_count(text: str) -> int:
    """Rough offline token estimator (~4 chars per token in English)."""
    return max(1, (len(text) + 3) // 4)

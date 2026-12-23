"""Pydantic schemas for the Week 7 Support Ticket Triage Service."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

Category = Literal["billing", "bug", "account", "feature_request", "other"]
Urgency = Literal["low", "medium", "high"]
CustomerTier = Literal["free", "pro", "enterprise"]


class TicketInput(BaseModel):
    """Raw incoming customer support ticket."""

    id: str = Field(min_length=1, description="Unique ticket identifier")
    subject: str = Field(default="", description="Ticket subject line")
    body: str = Field(min_length=1, description="Raw customer message text")
    customer_email: str = Field(default="unknown@example.com")
    customer_tier: CustomerTier = Field(default="free")

    def to_prompt_text(self) -> str:
        """Format ticket cleanly as untrusted user data for the LLM."""
        return (
            f"Ticket ID: {self.id}\n"
            f"Customer Tier: {self.customer_tier}\n"
            f"Subject: {self.subject}\n"
            f"Body:\n{self.body.strip()}"
        )


class TriageSchema(BaseModel):
    """Strict structured output returned by the LLM (matches Week 7 `Triage` contract)."""

    category: Category
    urgency: Urgency
    summary: str = Field(min_length=5, max_length=300)
    confidence: float = Field(default=0.85, ge=0.0, le=1.0)
    suggested_action: str = Field(default="Assign to queue owner for review", min_length=3)


class TokenUsage(BaseModel):
    """Token counts returned by an LLM API call."""

    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


class CostEstimate(BaseModel):
    """Estimated API cost in USD."""

    model: str
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    input_cost_usd: float = Field(ge=0.0)
    output_cost_usd: float = Field(ge=0.0)
    total_cost_usd: float = Field(ge=0.0)


class TriageResult(BaseModel):
    """Enriched triage decision ready for downstream routing & alerting."""

    ticket_id: str
    category: Category
    urgency: Urgency
    summary: str
    confidence: float = Field(ge=0.0, le=1.0)
    suggested_action: str
    routing_queue: str
    sla_hours: int = Field(gt=0)
    model: str
    stop_reason: str
    usage: TokenUsage
    cost: CostEstimate


class TriageOutcome(BaseModel):
    """Per-ticket outcome capturing either a validated result or a structured error."""

    ticket_id: str
    ok: bool
    result: TriageResult | None = None
    error_type: str | None = None
    error_message: str | None = None


class TriageBatchReport(BaseModel):
    """Aggregated report for a batch of triaged support tickets."""

    total_tickets: int
    succeeded: int
    failed: int
    by_category: dict[str, int]
    by_urgency: dict[str, int]
    total_input_tokens: int
    total_output_tokens: int
    total_cost_usd: float
    outcomes: list[TriageOutcome]

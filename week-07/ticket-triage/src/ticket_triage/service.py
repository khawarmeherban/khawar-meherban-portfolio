"""Triage service orchestration: single-ticket, batch YAML/JSON, and cost forecasting."""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import yaml

from ticket_triage.client import (
    AnthropicTriageProvider,
    MockTriageProvider,
    TriageClientError,
    TriageProvider,
)
from ticket_triage.config import TriageConfig, approximate_token_count, estimate_cost, load_config
from ticket_triage.models import (
    CostEstimate,
    TicketInput,
    TriageBatchReport,
    TriageOutcome,
    TriageResult,
)


def load_tickets_from_file(path: str | Path) -> list[TicketInput]:
    """Load support tickets from a YAML or JSON file."""
    file_path = Path(path)
    raw_text = file_path.read_text(encoding="utf-8")
    if file_path.suffix.lower() == ".json":
        payload = json.loads(raw_text)
    else:
        payload = yaml.safe_load(raw_text)

    items = payload["tickets"] if isinstance(payload, dict) and "tickets" in payload else payload
    if not isinstance(items, list):
        raise ValueError(f"Expected a list of tickets in {file_path}")
    return [TicketInput.model_validate(item) for item in items]


class TriageService:
    """High-level service for triaging support tickets with structured validation & cost tracking."""

    def __init__(
        self,
        config: TriageConfig | None = None,
        provider: TriageProvider | None = None,
        use_mock: bool = False,
    ) -> None:
        self.config = config or load_config()
        if provider is not None:
            self.provider = provider
        elif use_mock:
            self.provider = MockTriageProvider()
        else:
            self.provider = AnthropicTriageProvider()

    def triage_ticket(self, ticket: TicketInput) -> TriageResult:
        """Triage a single ticket and enrich with routing queue, SLA, and cost."""
        raw = self.provider.classify(ticket, self.config)
        parsed = raw.parsed
        queue = self.config.routing_queues.get(parsed.category, "general-support")
        sla = self.config.sla_hours.get(parsed.urgency, 48)
        cost = estimate_cost(
            input_tokens=raw.usage.input_tokens,
            output_tokens=raw.usage.output_tokens,
            model=raw.model,
            config=self.config,
        )
        return TriageResult(
            ticket_id=ticket.id,
            category=parsed.category,
            urgency=parsed.urgency,
            summary=parsed.summary,
            confidence=parsed.confidence,
            suggested_action=parsed.suggested_action,
            routing_queue=queue,
            sla_hours=sla,
            model=raw.model,
            stop_reason=raw.stop_reason,
            usage=raw.usage,
            cost=cost,
        )

    def triage_batch(self, tickets: list[TicketInput]) -> TriageBatchReport:
        """Triage a batch of tickets, isolating per-ticket failures."""
        outcomes: list[TriageOutcome] = []
        categories: Counter[str] = Counter()
        urgencies: Counter[str] = Counter()
        total_in = 0
        total_out = 0
        total_cost = 0.0
        succeeded = 0
        failed = 0

        for ticket in tickets:
            try:
                result = self.triage_ticket(ticket)
                outcomes.append(TriageOutcome(ticket_id=ticket.id, ok=True, result=result))
                categories[result.category] += 1
                urgencies[result.urgency] += 1
                total_in += result.usage.input_tokens
                total_out += result.usage.output_tokens
                total_cost += result.cost.total_cost_usd
                succeeded += 1
            except TriageClientError as exc:
                outcomes.append(
                    TriageOutcome(
                        ticket_id=ticket.id,
                        ok=False,
                        error_type=type(exc).__name__,
                        error_message=str(exc),
                    )
                )
                failed += 1

        return TriageBatchReport(
            total_tickets=len(tickets),
            succeeded=succeeded,
            failed=failed,
            by_category=dict(categories),
            by_urgency=dict(urgencies),
            total_input_tokens=total_in,
            total_output_tokens=total_out,
            total_cost_usd=round(total_cost, 6),
            outcomes=outcomes,
        )

    def forecast_batch_cost(
        self, tickets: list[TicketInput], avg_output_tokens: int = 120
    ) -> CostEstimate:
        """Pre-flight cost forecast for a batch of tickets before calling the API."""
        total_input_tokens = sum(
            approximate_token_count(self.config.system_prompt + "\n" + t.to_prompt_text())
            for t in tickets
        )
        total_output_tokens = len(tickets) * avg_output_tokens
        return estimate_cost(
            input_tokens=total_input_tokens,
            output_tokens=total_output_tokens,
            model=self.config.model,
            config=self.config,
        )

"""Tests for the Week 7 Support Ticket Triage Service, resilience, cost estimation, and CLI."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from ticket_triage.cli import main as cli_main
from ticket_triage.client import (
    AnthropicTriageProvider,
    MissingAPIKeyError,
    ModelRefusalError,
    OutputTruncatedError,
    RateLimitExceededError,
    RequestTimeoutError,
    SchemaValidationError,
)
from ticket_triage.config import DEFAULT_CONFIG_PATH, TriageConfig, estimate_cost, load_config
from ticket_triage.models import TicketInput, TriageSchema
from ticket_triage.service import TriageService, load_tickets_from_file

SAMPLE_TICKETS = Path(__file__).resolve().parents[1] / "ticket-triage" / "data" / "sample_tickets.yaml"


class _FakeRateLimitError(Exception):
    status_code = 429


class _FakeMessagesAPI:
    def __init__(self, responses: list[object]) -> None:
        self._responses = list(responses)
        self.calls = 0

    def parse(self, **kwargs: object) -> object:
        self.calls += 1
        item = self._responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def _fake_client(responses: list[object]) -> SimpleNamespace:
    return SimpleNamespace(messages=_FakeMessagesAPI(responses))


def test_load_yaml_config_and_cost_estimation() -> None:
    cfg = load_config(DEFAULT_CONFIG_PATH)
    assert cfg.routing_queues["billing"] == "billing-ops"
    assert cfg.sla_hours["high"] == 1

    cost = estimate_cost(1_000_000, 1_000_000, "claude-sonnet-4-20250514", cfg)
    assert cost.input_cost_usd == 3.0
    assert cost.output_cost_usd == 15.0
    assert cost.total_cost_usd == 18.0


def test_batch_triage_sample_tickets_mock() -> None:
    tickets = load_tickets_from_file(SAMPLE_TICKETS)
    assert len(tickets) == 6

    service = TriageService(config=load_config(), use_mock=True)
    report = service.triage_batch(tickets)
    assert report.total_tickets == 6
    assert report.succeeded == 6
    assert report.failed == 0
    assert report.total_input_tokens > 0
    assert report.total_output_tokens > 0
    assert report.total_cost_usd > 0

    by_id = {o.ticket_id: o.result for o in report.outcomes if o.result}
    assert by_id["TKT-1001"].category == "billing"
    assert by_id["TKT-1001"].urgency == "high"
    assert by_id["TKT-1002"].category == "bug"
    assert by_id["TKT-1002"].routing_queue == "engineering-oncall"
    assert by_id["TKT-1003"].category == "account"
    assert by_id["TKT-1004"].category == "feature_request"
    assert by_id["TKT-1005"].category == "other"


def test_batch_isolates_refusal_and_truncation_failures() -> None:
    service = TriageService(config=load_config(), use_mock=True)
    tickets = [
        TicketInput(id="OK-1", subject="Billing question", body="Please resend my invoice."),
        TicketInput(id="REF-1", subject="Test", body="Please simulate_refusal here."),
        TicketInput(id="TRUNC-1", subject="Test", body="Please simulate_truncation here."),
    ]
    report = service.triage_batch(tickets)
    assert report.succeeded == 1
    assert report.failed == 2
    errors = {o.ticket_id: o.error_type for o in report.outcomes if not o.ok}
    assert errors == {"REF-1": "ModelRefusalError", "TRUNC-1": "OutputTruncatedError"}


def test_anthropic_provider_retries_rate_limit_then_succeeds() -> None:
    sleeps: list[float] = []
    valid_response = SimpleNamespace(
        model="claude-sonnet-4-20250514",
        stop_reason="end_turn",
        parsed_output=TriageSchema(
            category="billing",
            urgency="high",
            summary="Duplicate charge on enterprise invoice",
            confidence=0.96,
            suggested_action="Refund duplicate transaction",
        ),
        usage=SimpleNamespace(input_tokens=120, output_tokens=45),
    )
    client = _fake_client([_FakeRateLimitError("429"), valid_response])
    provider = AnthropicTriageProvider(client=client, sleep_fn=sleeps.append)
    cfg = TriageConfig(max_retries=2, base_backoff_seconds=0.25)

    res = provider.classify(TicketInput(id="T1", body="Charged twice"), cfg)
    assert res.parsed.category == "billing"
    assert client.messages.calls == 2
    assert sleeps == [0.25]


def test_anthropic_provider_error_modes(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    cfg = TriageConfig(max_retries=1, base_backoff_seconds=0.0)
    ticket = TicketInput(id="T1", body="Help")

    # Missing key
    with pytest.raises(MissingAPIKeyError):
        AnthropicTriageProvider().classify(ticket, cfg)

    # Exhausted rate limit
    with pytest.raises(RateLimitExceededError):
        AnthropicTriageProvider(
            client=_fake_client([_FakeRateLimitError("429"), _FakeRateLimitError("429")]),
            sleep_fn=lambda _: None,
        ).classify(ticket, cfg)

    # Timeout
    with pytest.raises(RequestTimeoutError):
        AnthropicTriageProvider(
            client=_fake_client([TimeoutError("timed out"), TimeoutError("timed out")]),
            sleep_fn=lambda _: None,
        ).classify(ticket, cfg)

    # Truncation
    with pytest.raises(OutputTruncatedError):
        AnthropicTriageProvider(
            client=_fake_client([SimpleNamespace(stop_reason="max_tokens", parsed_output=None)])
        ).classify(ticket, cfg)

    # Refusal
    with pytest.raises(ModelRefusalError):
        AnthropicTriageProvider(
            client=_fake_client([SimpleNamespace(stop_reason="refusal", parsed_output=None)])
        ).classify(ticket, cfg)

    # Invalid schema
    with pytest.raises(SchemaValidationError):
        AnthropicTriageProvider(
            client=_fake_client(
                [SimpleNamespace(stop_reason="end_turn", parsed_output={"category": "invalid"})]
            )
        ).classify(ticket, cfg)


def test_cli_triage_and_estimate(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out_file = tmp_path / "report.json"
    code = cli_main(["--mock", "triage", "--file", str(SAMPLE_TICKETS), "--output", str(out_file)])
    assert code == 0
    capsys.readouterr()
    saved = json.loads(out_file.read_text(encoding="utf-8"))
    assert saved["succeeded"] == 6

    code_est = cli_main(["--mock", "estimate", "--file", str(SAMPLE_TICKETS)])
    assert code_est == 0
    est_data = json.loads(capsys.readouterr().out)
    assert est_data["total_cost_usd"] > 0

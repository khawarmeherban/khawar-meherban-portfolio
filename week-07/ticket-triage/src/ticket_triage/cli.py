"""Command-line interface for the Week 7 Support Ticket Triage Service."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from ticket_triage.config import load_config
from ticket_triage.models import TicketInput
from ticket_triage.service import TriageService, load_tickets_from_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ticket-triage",
        description="Week 7 Support Ticket Triage CLI (Anthropic + Pydantic + PyYAML)",
    )
    parser.add_argument("--config", type=str, default=None, help="Path to triage_config.yaml")
    parser.add_argument(
        "--mock",
        action="store_true",
        help="Use deterministic offline mock provider instead of calling Anthropic API",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # Single or batch triage command
    triage_cmd = subparsers.add_parser("triage", help="Triage a single ticket or a YAML/JSON batch")
    group = triage_cmd.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", type=str, help="Raw ticket body text")
    group.add_argument("--file", type=str, help="Path to YAML or JSON file containing tickets")
    triage_cmd.add_argument("--ticket-id", default="TKT-CLI-001", help="Ticket ID for --text mode")
    triage_cmd.add_argument("--subject", default="", help="Ticket subject for --text mode")
    triage_cmd.add_argument(
        "--tier", choices=["free", "pro", "enterprise"], default="pro", help="Customer tier"
    )
    triage_cmd.add_argument("--output", type=str, default=None, help="Optional JSON output path")

    # Pre-flight cost estimation command
    est_cmd = subparsers.add_parser("estimate", help="Estimate token usage and USD cost for a batch")
    est_cmd.add_argument("--file", type=str, required=True, help="Path to YAML/JSON tickets file")
    est_cmd.add_argument("--avg-output-tokens", type=int, default=120)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    config = load_config(args.config)
    use_mock = args.mock or os.getenv("TRIAGE_PROVIDER", "").lower() == "mock"
    service = TriageService(config=config, use_mock=use_mock)

    if args.command == "estimate":
        tickets = load_tickets_from_file(args.file)
        estimate = service.forecast_batch_cost(tickets, avg_output_tokens=args.avg_output_tokens)
        print(estimate.model_dump_json(indent=2))
        return 0

    if args.command == "triage":
        if args.text:
            ticket = TicketInput(
                id=args.ticket_id,
                subject=args.subject,
                body=args.text,
                customer_tier=args.tier,
            )
            result = service.triage_ticket(ticket)
            output_json = result.model_dump_json(indent=2)
        else:
            tickets = load_tickets_from_file(args.file)
            report = service.triage_batch(tickets)
            output_json = report.model_dump_json(indent=2)

        if args.output:
            out_path = Path(args.output)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(output_json, encoding="utf-8")
            print(f"Wrote triage output to {out_path}")
        else:
            print(output_json)
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())

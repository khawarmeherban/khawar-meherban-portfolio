"""End-to-end stdio JSON-RPC 2.0 tests for all 3 Week 7 MCP servers."""

from __future__ import annotations

import json
from pathlib import Path

from mcp_servers.mcp_client_demo import StdioMCPClient

MCP_DIR = Path(__file__).resolve().parents[1] / "mcp_servers"


def test_mcp_1_ticket_triage_server() -> None:
    client = StdioMCPClient(MCP_DIR / "ticket_triage_mcp.py")
    try:
        init = client.initialize()
        assert init["result"]["serverInfo"]["name"] == "ticket-triage-mcp"

        tools = {t["name"] for t in client.list_tools()}
        assert {"triage_ticket", "triage_batch_file", "estimate_triage_cost", "get_routing_rules"} <= tools

        triaged = client.call_tool(
            "triage_ticket",
            {
                "ticket_id": "TKT-MCP-1",
                "subject": "Charged twice on invoice #99",
                "body": "Please refund our duplicate billing charge urgently.",
                "customer_tier": "enterprise",
                "use_mock": True,
            },
        )
        assert triaged["category"] == "billing"
        assert triaged["urgency"] == "high"
        assert triaged["routing_queue"] == "billing-ops"

        batch = client.call_tool("triage_batch_file", {"use_mock": True})
        assert batch["succeeded"] == 6

        cost = client.call_tool("estimate_triage_cost", {"input_tokens": 500_000, "output_tokens": 100_000})
        assert cost["total_cost_usd"] == 3.0

        cfg_text = client.read_resource("triage://config")
        assert "routing_queues" in cfg_text
    finally:
        client.close()


def test_mcp_2_knowledge_base_server() -> None:
    client = StdioMCPClient(MCP_DIR / "knowledge_base_mcp.py")
    try:
        init = client.initialize()
        assert init["result"]["serverInfo"]["name"] == "knowledge-base-mcp"

        tools = {t["name"] for t in client.list_tools()}
        assert {"search_runbooks", "get_escalation_policy", "list_known_issues"} <= tools

        runbooks = client.call_tool("search_runbooks", {"query": "sso locked", "category": "account"})
        assert len(runbooks) >= 1
        assert runbooks[0]["id"] == "RB-ACCT-001"

        policy = client.call_tool("get_escalation_policy", {"category": "bug", "urgency": "high"})
        assert policy["page_oncall"] is True
        assert policy["sla_hours"] == 1
        assert policy["channel"] == "#eng-oncall"

        open_issues = client.call_tool("list_known_issues", {"status": "open"})
        assert len(open_issues) >= 2

        kb_text = client.read_resource("kb://runbooks")
        assert "RB-BILL-001" in kb_text
    finally:
        client.close()


def test_mcp_3_ticket_store_server(tmp_path: Path) -> None:
    db_file = tmp_path / "test_tickets.db"
    client = StdioMCPClient(
        MCP_DIR / "ticket_store_mcp.py",
        env={"TICKET_STORE_DB": str(db_file)},
    )
    try:
        init = client.initialize()
        assert init["result"]["serverInfo"]["name"] == "ticket-store-mcp"

        tools = {t["name"] for t in client.list_tools()}
        assert {
            "save_triaged_ticket",
            "query_tickets",
            "update_ticket_status",
            "get_triage_metrics",
        } <= tools

        saved = client.call_tool(
            "save_triaged_ticket",
            {
                "ticket_id": "TKT-DB-1",
                "category": "bug",
                "urgency": "high",
                "summary": "Checkout webhook returning HTTP 500",
                "routing_queue": "engineering-oncall",
                "sla_hours": 1,
                "cost_usd": 0.0012,
            },
        )
        assert saved["saved"] is True

        queried = client.call_tool("query_tickets", {"category": "bug", "urgency": "high"})
        assert len(queried) == 1
        assert queried[0]["ticket_id"] == "TKT-DB-1"

        updated = client.call_tool(
            "update_ticket_status", {"ticket_id": "TKT-DB-1", "status": "resolved"}
        )
        assert updated["status"] == "resolved"

        metrics = client.call_tool("get_triage_metrics")
        assert metrics["total_tickets"] == 1
        assert metrics["by_status"]["resolved"] == 1

        stats_json = json.loads(client.read_resource("tickets://stats"))
        assert stats_json["total_tickets"] == 1
    finally:
        client.close()

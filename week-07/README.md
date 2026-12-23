# Week 7 — Calling LLM APIs + Support Ticket Triage Service + 3 MCP Servers

Complete implementation of **Week 7: Calling LLM APIs** from the [Edversity Forward Deployed Engineer (FDE) Program](https://fde-program.edversity.ai/), plus **3 Model Context Protocol (MCP) servers** extending the triage service for AI agents.

## Project Structure

```text
week-07/
├── pyproject.toml                       # Project metadata, CLI entrypoint, and dependencies
├── .env.example                         # Environment variable template (never commit .env)
├── .gitignore                           # Secret & artifact protection
├── WEEK7_CHECKPOINT.md                  # Week 7 checkpoint mastery & verification checklist
├── exercises/                           # Live Session: "Your First LLM Requests"
│   ├── demo1_smallest_request.py        # Demo 1: Minimal Messages API request + token usage
│   ├── demo2_system_prompts.py          # Demo 2: System prompts, multi-turn roles, truncation
│   └── demo3_structured_outputs.py      # Demo 3: Pydantic Triage + client.messages.parse()
├── ticket-triage/                       # Guided Build & Assignment: "Ship the Triage Service"
│   ├── config/triage_config.yaml        # Model, retries, timeouts, pricing, queues, SLAs
│   ├── data/sample_tickets.yaml         # Sample support tickets across all 5 categories
│   └── src/ticket_triage/
│       ├── models.py                    # Pydantic schemas (TicketInput, TriageSchema, Reports)
│       ├── config.py                    # YAML config loader & USD cost estimator
│       ├── client.py                    # Resilient Anthropic & offline Mock providers
│       ├── service.py                   # Single/batch triage orchestrator & cost forecasting
│       └── cli.py                       # Command-line interface (`ticket-triage`)
├── mcp_servers/                         # 3 Additional MCP Servers (stdio JSON-RPC 2.0)
│   ├── mcp_stdio.py                     # Spec-compliant MCP 2024-11-05 stdio server runtime
│   ├── ticket_triage_mcp.py             # MCP #1: Triage tickets, batches, routing & cost
│   ├── knowledge_base_mcp.py            # MCP #2: Support runbooks, escalations, known issues
│   ├── ticket_store_mcp.py              # MCP #3: SQLite ticket persistence & triage analytics
│   ├── mcp_config.json                  # Ready-to-use MCP host configuration
│   └── mcp_client_demo.py               # End-to-end client orchestrating all 3 MCP servers
└── tests/                               # Automated test suite
    ├── test_exercises.py                # Live session exercise tests
    ├── test_ticket_triage.py            # Triage service, retries, error modes & CLI tests
    └── test_mcp_servers.py              # Subprocess stdio JSON-RPC tests for all 3 MCPs
```

## Quick Start

### 1. Run Live Session Exercises (Offline Mock or Live Anthropic Key)
```powershell
python exercises/demo1_smallest_request.py --mock
python exercises/demo2_system_prompts.py --mock
python exercises/demo3_structured_outputs.py --mock
```
To run against the live Anthropic API, export `ANTHROPIC_API_KEY` and omit `--mock`.

### 2. Run the Support Ticket Triage CLI
```powershell
$env:PYTHONPATH = "ticket-triage/src"

# Single ticket triage
python -m ticket_triage.cli --mock triage --subject "Double charged" --text "Invoice #88412 charged twice!"

# Batch triage from YAML
python -m ticket_triage.cli --mock triage --file ticket-triage/data/sample_tickets.yaml

# Pre-flight token & cost estimation
python -m ticket_triage.cli --mock estimate --file ticket-triage/data/sample_tickets.yaml
```

### 3. Run the 3 MCP Servers Demo
```powershell
python mcp_servers/mcp_client_demo.py
```

#### Registered MCP Servers (`mcp_servers/mcp_config.json`)
1. **`ticket-triage-mcp`** (`mcp_servers/ticket_triage_mcp.py`)
   - Tools: `triage_ticket`, `triage_batch_file`, `estimate_triage_cost`, `get_routing_rules`
   - Resources: `triage://config`, `triage://sample-tickets`
2. **`knowledge-base-mcp`** (`mcp_servers/knowledge_base_mcp.py`)
   - Tools: `search_runbooks`, `get_escalation_policy`, `list_known_issues`
   - Resources: `kb://runbooks`, `kb://known-issues`
3. **`ticket-store-mcp`** (`mcp_servers/ticket_store_mcp.py`)
   - Tools: `save_triaged_ticket`, `query_tickets`, `update_ticket_status`, `get_triage_metrics`
   - Resources: `tickets://stats`

### 4. Run Automated Tests
```powershell
pytest -v
```

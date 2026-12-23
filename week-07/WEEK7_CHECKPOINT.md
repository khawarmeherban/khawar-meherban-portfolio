# Week 7 Checkpoint — Calling LLM APIs

Self-verification and mastery summary for **Week 7: Calling LLM APIs** (`https://fde-program.edversity.ai/`).

## 1. Demystifying LLMs
- **How LLMs work:** Pre-trained next-token predictors fine-tuned with instruction/preference tuning. They operate on subword tokens (~3–4 characters in English), not whole words, and generate outputs sequentially one token at a time.
- **Why LLMs can be confidently wrong:** Next-token probability maximization optimizes for plausible continuations rather than verified ground truth, and knowledge is bounded by the training cutoff. Production software therefore constrains outputs with schemas, grounding, and explicit error handling.

## 2. Anatomy of an LLM API Request & Response
- **Stateless conversation model:** Each API call (`client.messages.create` / `client.messages.parse`) sends `model`, `max_tokens`, optional `system` instructions, and the `messages` array (`user` / `assistant` turns).
- **Observability fields:** Every response returns `usage.input_tokens`, `usage.output_tokens`, and `stop_reason` (`end_turn`, `max_tokens`, `refusal`, `stop_sequence`). Always inspect `stop_reason` before trusting the output.

## 3. API Key Security & Environment Setup
- `ANTHROPIC_API_KEY` is read exclusively from environment variables (`os.getenv("ANTHROPIC_API_KEY")`).
- `.gitignore` explicitly excludes `.env`, `.env.local`, and `*.key`; `.env.example` documents required variables with placeholder values only.

## 4. Structured Outputs with Pydantic
- Instead of regex-parsing free-form text, `TriageSchema` defines strict `Literal` constraints for `category` (`billing`, `bug`, `account`, `feature_request`, `other`), `urgency` (`low`, `medium`, `high`), `summary`, `confidence`, and `suggested_action`.
- `AnthropicTriageProvider` uses `client.messages.parse(..., output_format=TriageSchema)` and validates the parsed output with Pydantic.

## 5. Production Error Handling
Implemented in `ticket-triage/src/ticket_triage/client.py`:
- **Missing API key:** Fails fast with `MissingAPIKeyError`.
- **Rate limits (HTTP 429) & timeouts:** Bounded retries with exponential backoff (`max_retries`, `base_backoff_seconds`), raising `RateLimitExceededError` or `RequestTimeoutError` when exhausted.
- **Truncated outputs (`stop_reason == "max_tokens"`):** Explicitly rejected with `OutputTruncatedError`.
- **Model refusals (`stop_reason == "refusal"`):** Explicitly caught and surfaced as `ModelRefusalError`.
- **Batch isolation:** `TriageService.triage_batch()` isolates per-ticket failures into `TriageOutcome(ok=False, ...)` so one bad ticket never crashes the batch.

## 6. Token & Cost Estimation
- `estimate_cost()` in `ticket-triage/src/ticket_triage/config.py` computes input, output, and total USD cost from per-million token rates defined in `ticket-triage/config/triage_config.yaml`.
- `ticket-triage estimate --file ticket-triage/data/sample_tickets.yaml` forecasts batch cost prior to sending live requests.

## 7. Verification Checklist
- [x] Live Session Demo 1: Minimal authenticated request (`exercises/demo1_smallest_request.py`)
- [x] Live Session Demo 2: System prompts, multi-turn roles, and truncation (`exercises/demo2_system_prompts.py`)
- [x] Live Session Demo 3: Structured outputs with Pydantic `Triage` (`exercises/demo3_structured_outputs.py`)
- [x] Guided Build & Assignment: Shipped `ticket-triage` service & CLI (`ticket-triage/`)
- [x] Additional 3 MCP Servers: `ticket-triage-mcp`, `knowledge-base-mcp`, `ticket-store-mcp` (`mcp_servers/`)
- [x] Automated unit + integration + stdio MCP tests passing (`pytest`)

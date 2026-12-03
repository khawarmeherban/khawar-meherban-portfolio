# Week 7 — calling LLM APIs

The [official curriculum](https://fde-program.edversity.ai/) lists Week 7 as
“Lessons coming soon”; the lesson overview URL currently returns 404. The
following work is therefore a **supplementary exercise**, not a claim that an
official Week 7 assignment was completed.

## Supplementary inventory assessment

The Gemini client is integrated into the Noor Foods API project at
`week-04/noor-foods-db/noor-foods-api/src/noor_foods_api/llm.py`. It sends a
bounded inventory batch to Gemini's `generateContent` REST API and validates
the structured JSON response with Pydantic.

The module uses environment-only `GEMINI_API_KEY`, configurable model and
output-token limits, bounded timeouts/retries, explicit handling for rate
limits and provider/network failures, and exact product-ID completeness
checks. The repeatable evaluation command is:

```powershell
Set-Location .\week-04\noor-foods-db\noor-foods-api
uv run python scripts/evaluate_inventory.py
```

Unit tests use an HTTP mock and do not require a key. Live evaluation is
blocked until an authorized Gemini credential and network access are
available; do not commit or paste the key into source control.

# Progress and verification

## Current results

- **Week 4 API:** 52 tests passed, including PostgreSQL-backed product,
  authentication, order-transaction, and LLM module tests.
- **SQL practice:** executed against the running `noor_foods` database with
  `ON_ERROR_STOP=1`; safe temporary-table CRUD rolled back and join, paging,
  aggregation, and JSONB queries returned results.
- **Week 5:** personal-site layout checked in a browser at 375, 768, and 1440
  CSS pixels. Noor Foods page loaded live products/categories from the API;
  product search and detail requests succeeded, and the hidden order form
  remained hidden until staff sign-in.
- **Week 7:** deterministic mocked-provider tests cover request schema,
  missing/blank key, retries, rate limits, timeouts, malformed JSON/schema,
  response completeness, input bounds, and evaluation scoring. Live evaluation
  is not verified without an authorized Gemini key.
- **Quality/migrations:** Ruff lint and format checks passed; mypy reported no
  issues in 17 source files; Alembic reports revision `b5b77dde62e2` at head
  and no new upgrade operations; PostgreSQL Compose container is healthy.

## Outstanding or manual items

- Confirm DBeaver connection visually using the local connection details in
  `week-04/noor-foods-db/README.md`; SQL was verified through `psql`.
- Provision a staff account and run a browser order end-to-end if authorized
  credentials are available. API order/rollback tests pass.
- Publish `week-05/personal-site` to a separate GitHub Pages repository; this
  workspace does not create or enable a new remote repository.
- Week 7 course lessons remain unpublished, so the Gemini work is supplementary.
- MCP database access is not configured. It would require explicit creation
  of a least-privilege read-only database role.

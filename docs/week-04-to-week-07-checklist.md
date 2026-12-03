# Edversity FDE curriculum checklist: Weeks 4–7

**Source of truth:** the [official Edversity curriculum](https://fde-program.edversity.ai/).
The official site currently lists 17 Week 4 lessons, 9 Week 5 lessons, and
7 Week 6 lessons. It says Week 7 lessons are coming soon; its overview URL
returns 404. Any Week 7 implementation below is supplementary, not an official
assignment.

Statuses are evidence-based: **Completed**, **In Progress**, or **Blocked**.
The status applies to both the course lesson and its practical verification.

## Week 4 — APIs and databases

| Lesson/task | Implementation and files | Verification and actual result | Status |
| --- | --- | --- | --- |
| Week 4 overview | Existing Noor Foods database/API structure; [architecture](./architecture.md) | Repository structure and official scope reviewed. | Completed |
| Postgres and SQL | Existing [Compose file](../week-04/noor-foods-db/compose.yaml), persistent `noor-foods-data` volume | Local PostgreSQL answered through `psql`; DBeaver GUI connection not observed. | In Progress |
| Asking questions with SQL | [SQL practice script](../week-04/noor-foods-db/db/week-04-practice.sql) | Filters and ordering executed against real course data. | Completed |
| Joining tables | SQL practice: product/category/supplier INNER JOIN and customer/order LEFT JOIN | Both joins executed successfully against the local database. | Completed |
| Designing tables | Existing `db/01-schema.sql`, SQLModel entities, constraints and keys | Existing schema and Alembic baseline reviewed; no new table design exercise beyond the project schema. | Completed |
| Relationships between tables | SQLModel relationships and foreign keys; [database notes](./database.md) | API relationship and order tests pass. | Completed |
| Paging: one page at a time | SQL offset/keyset examples; `crud.list_orders` and `/orders` | SQL pages returned; API keyset pagination test passes. | Completed |
| JSON in Postgres | `products.attributes`/`reviews.details` JSONB; SQL `jsonb_each_text` example | JSONB key/value query executed successfully. | Completed |
| Practice: SQL on Noor Foods | [SQL practice script](../week-04/noor-foods-db/db/week-04-practice.sql) | CRUD used only a temporary table inside a rolled-back transaction; read queries succeeded. | Completed |
| Noor Foods API project | [API README](../week-04/noor-foods-db/noor-foods-api/README.md) | Existing FastAPI/SQLModel/PostgreSQL project and PostgreSQL test suite verified. | Completed |
| Tables as Python classes | `src/noor_foods_api/models.py` | SQLModel model definitions and relationships exercised by API tests. | Completed |
| Migrations with Alembic | `alembic/versions/`, API README | `alembic current` reports `b5b77dde62e2 (head)`; `alembic check` reports no new upgrade operations. | Completed |
| Products on the database | Product CRUD routes and `crud.py` | API product tests pass; database-backed list/search/detail verified in browser. | Completed |
| Routers, errors and logging | `routers/`, `main.py`, API error handlers | API test suite covers routes and status responses; request logging configured. | Completed |
| Orders and their items | Order/OrderItem models and `/orders` routes | API order and contract tests pass. | Completed |
| Placing an order in a transaction | `crud.create_order` | API tests verify stock reduction, insufficient stock handling, and rollback of a multi-item failure. | Completed |
| Client brief: products running low | `GET /products/low-stock`, API README scope/client reply | Direct SQL/API comparison returned the same ordered IDs: `38, 45, 61`. Threshold validation and client brief are documented. | Completed |

## Week 5 — Frontend for your API

| Lesson/task | Implementation and files | Verification and actual result | Status |
| --- | --- | --- | --- |
| Week 5 overview | Noor Foods frontend and separate personal website | Official lesson scope reviewed and project split documented. | Completed |
| HTML: a products page | [Noor Foods index](../week-05/Noor%20Food%20app/index.html) | Semantic product, search, staff sign-in, and order forms present; live page loaded. | Completed |
| CSS: a clean layout | `Noor Food app/css/style.css` | Product cards and forms render; hidden form display rule verified. | Completed |
| Flexbox and responsive design | CSS media query and Tailwind responsive classes | Personal site tested at 375/768/1440 widths; catalogue checked at 375 px without horizontal overflow. | Completed |
| Assignment: personal website with Tailwind | [personal site](../week-05/personal-site/index.html) | Tailwind CSS + daisyUI page opened and responsive grid verified in browser. GitHub Pages publication remains external/manual. | In Progress |
| JavaScript for Python programmers | `Noor Food app/js/app.js` | DOM creation, form events, request state, and error handling exercised in browser. | Completed |
| Calling your API from the page | `app.js`, API-backed products/categories/details | Browser requests returned HTTP 200 from local FastAPI/PostgreSQL; no mock catalogue data. | Completed |
| Forms: search and place an order | Search form, staff login form, authenticated order form | Search returned six live rice products; API order transaction tests pass. Browser order submission awaits a provisioned staff account. | In Progress |
| Week 5 checkpoint | [checkpoint answers](../week-05/checkpoint.md) | All seven conceptual questions answered; responsive and API behaviors checked. | Completed |

## Week 6 — Engineering with AI agents

| Lesson/task | Implementation and files | Verification and actual result | Status |
| --- | --- | --- | --- |
| Week 6 overview | [Week 6 exercise notes](../week-06/README.md) | Official lesson topics reviewed and workflow applied to project tasks. | Completed |
| How coding agents work and tools | `CLAUDE.md`, `.claude/agents/migration-reviewer.md` | Agent instructions and bounded read-only reviewer added. | Completed |
| Set up Claude Code for your project | API `CLAUDE.md`, `.claude/settings.json` | Equivalent project brief and scoped permissions exist; Claude Code itself is not installed/used in this Copilot session. | In Progress |
| Plan, implement, verify: stock deliveries | Existing stock-delivery model/route/transaction and tests | API project includes delivery creation; duplicate invoice and related API tests pass. | Completed |
| Using AI for programming decisions | [decision log](./decisions.md) | Alternatives, reasons, and trade-offs recorded. | Completed |
| Subagents, hooks, MCP and safe work | `.claude/agents/`, `.claude/hooks/block-env.py`, `.claude/settings.json` | Hook blocks secret `.env` and allows `.env.example`; MCP remains unconfigured pending explicit read-only DB role approval. | In Progress |
| Week 6 checkpoint | [checkpoint answers](../week-06/README.md) | Seven self-check questions answered; agent-runtime-specific Claude checks remain unverified. | In Progress |

## Week 7 — Calling LLM APIs

| Lesson/task | Implementation and files | Verification and actual result | Status |
| --- | --- | --- | --- |
| Official Week 7 lessons | Official curriculum says “Lessons coming soon”; `/lessons/week-07/overview` returns 404. | No official exercises are currently available to complete or verify. | Blocked |
| Supplementary Gemini connection | API `src/noor_foods_api/llm.py` | REST `generateContent` request implemented; API key is environment-only and never logged. | Completed |
| Structured output and Pydantic validation | `llm.py` Pydantic models and Gemini response schema | Unit tests reject malformed, coercible, incomplete, duplicate, and oversized inputs/outputs. | Completed |
| Token limits and provider failures | `config.py`, `llm.py` | Output-token cap, timeout, bounded retries, rate-limit and provider error handling tested with mock HTTP transport. | Completed |
| Repeatable evaluation | `scripts/evaluate_inventory.py`, `tests/fixtures/inventory_eval.jsonl` | Deterministic scoring tests pass; live accuracy measurement is blocked without an authorized API key. | In Progress |

## Final status rule

Do not mark a task complete based only on source files. Manual items and
provider/hosting dependencies stay open until their behavior is observed.

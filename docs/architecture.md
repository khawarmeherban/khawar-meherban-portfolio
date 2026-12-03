# Architecture

## Workspace layout

```text
week-04/noor-foods-db/
  compose.yaml                PostgreSQL 18 and persistent named volume
  db/                         source schema, seed data, SQL practice
  noor-foods-api/              FastAPI service (separate Git repository)
    src/noor_foods_api/
      models.py                SQLModel entities and API schemas
      crud.py                  database operations and order transactions
      routers/                 auth, categories, health, orders, products
      llm.py                   supplementary Gemini inventory assessment
    alembic/                   reviewed database migrations
    tests/                     PostgreSQL/API and LLM unit tests
    scripts/                   repeatable live LLM evaluation
week-05/
  Noor Food app/               live API catalogue and staff order UI
  personal-site/               Tailwind/daisyUI static assignment
docs/                           project documentation and curriculum tracking
```

## Request/data flow

1. The existing PostgreSQL database stores Noor Foods business data. The
   Compose file mounts the schema/seed files at initialization and uses the
   `noor-foods-data` named volume for persistence.
2. FastAPI routers validate requests and delegate database work to `crud.py`.
   SQLModel and SQLAlchemy manage records; Alembic manages schema revisions.
3. Staff-only writes require a bearer token. Order placement uses a database
   transaction to validate stock, create order items, and reduce stock
   atomically.
4. The Week 5 storefront calls the real product, category, detail, sign-in,
   and order endpoints. It never bundles product data or staff secrets.
5. The supplementary LLM module makes an outbound Gemini `generateContent`
   request only when explicitly called and configured. It is not part of API
   startup and does not add a public endpoint.

## Runtime configuration

The API reads `DATABASE_URL`, `JWT_SECRET_KEY`, `STAFF_REGISTRATION_KEY`,
`CORS_ORIGINS`, and optional Gemini settings from the API project's `.env` or
process environment. The committed `.env.example` contains placeholders only.
The existing database and API have their own Compose/configuration files; do
not create or reset a second database volume.

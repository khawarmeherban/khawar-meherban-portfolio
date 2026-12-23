# Edversity FDE training workspace

This workspace contains course exercises and the Noor Foods application used
for Weeks 4–7. Week 7 is not published by the course yet; the Gemini module is
clearly labeled as supplementary work.

## Technology stack

- Python, FastAPI, SQLModel, Alembic, PostgreSQL, and Docker Compose
- Semantic HTML, CSS, JavaScript, Tailwind CSS, and daisyUI
- Gemini REST API with Pydantic validation for the supplementary Week 7 work
- pytest, Ruff, mypy, and GitHub Actions

## Project map

- [`week-01/`](week-01/), [`week-02/`](week-02/), [`week-03/`](week-03/):
  earlier course exercises.
- [`week-04/noor-foods-db/`](week-04/noor-foods-db/): PostgreSQL schema,
  persistent Docker Compose database, and Noor Foods API project.
- [`week-04/products-api/`](week-04/products-api/): the earlier in-memory
  Products API exercise, retained separately from the database-backed API.
- [`week-05/Noor Food app/`](week-05/Noor%20Food%20app/): API-backed catalogue
  and staff order form.
- [`week-05/personal-site/`](week-05/personal-site/): Tailwind CSS and daisyUI
  personal website assignment.
- [`week-06/`](week-06/) and [`week-07/`](week-07/): agent workflow and
  supplementary LLM exercise notes.
- [`docs/`](docs/): architecture, database, API, decisions, progress, and the
  Week 4–7 completion checklist.

The database, API, Week 5 site, and this workspace have separate Git
boundaries. Check `git status` in the relevant project before staging; never
stage all changes from the workspace root.

## Run locally

Use Windows PowerShell. These commands start or use the existing persistent
database; **do not use `docker compose down -v`**, which deletes its data.

1. Start PostgreSQL:

   ```powershell
   Set-Location .\week-04\noor-foods-db
   docker compose up -d --wait
   ```

2. Configure and run the API:

   ```powershell
   Set-Location .\noor-foods-api
   Copy-Item .env.example .env
   # Set fresh JWT_SECRET_KEY and STAFF_REGISTRATION_KEY values in .env.
   uv sync
   uv run alembic upgrade head
   uv run fastapi dev
   ```

   The API documentation is at `http://127.0.0.1:8000/docs`. Keep `.env`
   private. The example database password is for this local practice database
   only.

3. In another terminal, serve the Noor Foods page:

   ```powershell
   Set-Location '.\week-05\Noor Food app'
   python -m http.server 5500
   ```

   Open `http://localhost:5500`. The API's `CORS_ORIGINS` must include that
   exact origin. The storefront loads live product data and requires a
   provisioned staff account to place an order.

4. To open the personal website, serve `week-05\personal-site` with Live Server
   or `python -m http.server 5501`. CDN styling requires internet access.

## Tests and checks

Run API commands from `week-04\noor-foods-db\noor-foods-api`:

```powershell
uv run pytest
uv run ruff check --no-cache .
uv run ruff format --check .
uv run mypy .
uv run alembic check
```

The PostgreSQL tests use a separate `noor_foods_test` database and roll back
test data. The Week 4 SQL practice script uses a temporary table for data
changes and reads the course database without modifying its persistent rows:

```powershell
Get-Content -Raw ..\db\week-04-practice.sql |
  docker exec -i noor-foods-db psql -U postgres -d noor_foods -v ON_ERROR_STOP=1
```

The optional Week 7 evaluation requires `GEMINI_API_KEY`:

```powershell
uv run python scripts/evaluate_inventory.py
```

See [docs/progress.md](docs/progress.md) for verified results and
[docs/week-04-to-week-07-checklist.md](docs/week-04-to-week-07-checklist.md)
for every curriculum item and its status.

## Automation and roadmap

GitHub Actions runs the Noor Foods API lint, format, type, and test checks
against PostgreSQL. Remaining manual items and their evidence are recorded in
[docs/progress.md](docs/progress.md); the main follow-ups are the DBeaver GUI
exercise, an authorized browser order, and live Gemini evaluation when a key is
available. Week 7 remains supplementary until the official lessons are
published.

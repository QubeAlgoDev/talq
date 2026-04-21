# Talq Backend

FastAPI backend for the Talq AI practice studio.

## Quick start

```bash
cd backend
cp .env.example .env
docker-compose up -d db redis   # Start Postgres + Redis
pip install -e ".[dev]"         # Install deps
alembic upgrade head            # Run migrations
uvicorn app.main:app --reload   # Start dev server at :8000
```

## Project layout

```
app/
  main.py          — FastAPI app factory
  config.py        — Pydantic settings (reads .env)
  api/             — Route modules (one file per resource)
  services/        — Business logic (no HTTP imports)
  models/          — SQLAlchemy ORM models
  schemas/         — Pydantic request/response schemas
  db/              — Session factory, migrations
  workers/         — Background jobs
  integrations/    — Clerk, Stripe, AI providers, S3/R2
tests/             — pytest + pytest-asyncio (real Postgres, mocked AI)
alembic/           — Database migrations
```

## Key rules

- **Never commit secrets.** Use `.env` locally (gitignored).
- **Every endpoint needs a test.** Tests hit real Postgres, mock AI providers.
- **Pricing constants live in `services/pricing.py`.** One-line changes only.
- **All AI scoring goes through `services/usage.charge()`.** No side channels.
- **Every commit carries a roadmap tag.** Either `[P0-briefing] ...` as a subject prefix, or `Refs: P0-briefing` as a trailer on a `feat(scope): ...` subject. The commit-msg hook at `../.githooks/commit-msg` enforces this — plain `feat:` or `chore:` without a tag will be rejected. Canonical tags live in [../cowork/docs/ROADMAP.md](../cowork/docs/ROADMAP.md); scaffolding-style work uses the infra tag that fits (`infra-backend`, `infra-auth`, `infra-billing`, `infra-usage`). Full format in [../CLAUDE.md](../CLAUDE.md).

## Running tests

```bash
# Requires Postgres running on localhost:5432
APP_ENV=testing pytest -v
```

## API docs

Start the dev server and visit `http://localhost:8000/docs` for Swagger UI.

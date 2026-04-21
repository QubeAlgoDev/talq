# Talq — Coding Conventions

Claude Code: when in doubt, follow this file. When it conflicts with what you see in the repo, fix the repo.

## General

- **Small PRs.** Target < 400 lines changed per PR. Split larger work.
- **Branch naming:** `feat/short-name`, `fix/short-name`, `p0/briefing-extraction` (for roadmap items).
- **Never commit secrets.** Use `.env` files locally (gitignored), secret manager in prod.
- **Never amend or force-push** to a branch that's already been reviewed.

### Commit format (traces to backlog)

Every commit on a feature branch ties back to a roadmap item. Two supported shapes — pick one per commit:

```
# Subject prefix (preferred for single-item commits)
[P0-briefing] extract transcript metadata from upload handler

# Conventional commit + trailer (preferred for multi-file refactors)
feat(scoring): add recall dimension to rubric

Implements the fourth scoring axis described in API-CONTRACT §3.2.
Includes migration 0007 and a rubric unit test.

Refs: P1-scoring-recall
```

Rules:

- **Subject line** uses conventional commit types (`feat:`, `fix:`, `chore:`, `refactor:`, `test:`, `docs:`) when you're not using the bracketed `[P#-slug]` prefix. Pick one convention per commit — don't combine.
- **Backlog reference is required** on every commit except trivial typo/formatting-only changes. Use `Refs: P<n>-<slug>` in the trailer, or the `[P<n>-<slug>]` subject prefix. The slug matches the roadmap item's kebab-case ID.
- **Banned subjects:** bare `wip`, `fix`, `update`, `updates`, `more changes`, `address comments`, `cr`, `pr feedback`. If you addressed review comments, say which ones: `fix(auth): handle expired token case from review`.
- **One logical change per commit.** Don't pile unrelated fixes into one commit even if they're on the same branch.
- **If the work isn't on the roadmap**, stop and add it to `docs/ROADMAP.md` (and let the 08:00 dev dashboard refresh pick it up). Commits must not introduce scope that isn't tracked.
- **Body is optional for small changes**, required when the "why" isn't obvious from the diff. Reference the relevant doc section when a design decision is involved (e.g. "per PRICING.md §4").
- **Co-authored commits** from pair sessions or Claude Code runs include `Co-authored-by:` trailers so the blame trail stays honest.

## Backend (FastAPI / Python)

### Layout
```
backend/
  app/
    main.py              # FastAPI app factory
    api/                 # Route modules, one file per resource
      panels.py
      takes.py
      briefings.py
      billing.py
      orgs.py
    services/            # Business logic, no HTTP
      scoring.py
      pricing.py         # ← single source of truth for allocations
      transcription.py
      extraction.py
    models/              # SQLAlchemy models
    schemas/             # Pydantic request/response schemas
    db/                  # Session, migrations
    workers/             # Background jobs
    integrations/        # Clerk, Stripe, RevenueCat, Anthropic, OpenAI, Gemini
  tests/
    test_panels.py
    test_takes.py
    ...
  alembic/               # Migrations
  pyproject.toml
```

### Style
- Python 3.11+
- Full type hints (`from __future__ import annotations` where needed)
- `ruff` for lint + format. Config in `pyproject.toml`.
- `mypy --strict` for the `services/` and `models/` directories.
- Async by default. Only use sync for CPU-bound work in worker processes.

### Testing
- `pytest` + `pytest-asyncio`
- Integration tests use a real Postgres (via `testcontainers` or a dedicated test DB), not SQLite
- **No mocked DB.** Burned too many times. Always hit a real Postgres in tests.
- Mocked AI providers — use a fixture that returns canned responses. Never hit Claude/OpenAI in CI.
- Target: ≥ 80% coverage on `services/`, ≥ 60% on routes.
- Run on every PR via GitHub Actions.

### Database
- All migrations via Alembic. No ad-hoc schema changes.
- Review every generated migration before committing. Alembic occasionally drops indexes you want to keep.
- Never run `DROP TABLE` or `DROP COLUMN` without an ADR explaining the data migration plan.

## iOS / macOS (Swift)

### Layout
```
ios/
  TalqApp.swift                # @main, platform selection
  App/                         # Shared app shell
  Features/
    Panels/                    # Panel list, CRUD
    Recorder/                  # Audio + take capture
    Dashboard/                 # Per-panel scores
    Upgrade/                   # Paywall, Pro flow
    Onboarding/
  Core/
    Networking/                # API client, typed endpoints
    Persistence/               # Core Data or SwiftData
    Audio/                     # AVAudioEngine wrappers
    Billing/                   # StoreKit 2 + RevenueCat
    Auth/                      # Clerk iOS SDK
  DesignSystem/                # Colors, typography, components
  TalqTests/                   # XCTest unit tests
  TalqUITests/                 # UI tests via XCUITest
```

### Style
- Swift 5.9+, SwiftUI first
- Multiplatform SwiftUI for iOS + macOS (shared feature modules)
- Use `@Observable` (iOS 17+) — we can require iOS 16 minimum but prefer 17
- One view per file unless the helpers are trivial
- SwiftLint on every PR

### Testing
- XCTest for logic
- XCUITest for critical flows (signup, first take, upgrade)
- Snapshot tests for design system components via `swift-snapshot-testing`
- Tests run on every PR via GitHub Actions using macOS runner with Xcode

### Distribution
- App Store Connect for both iOS and Mac App Store
- Separate notarized DMG for direct Mac download (keeps 30% Apple doesn't get)
- TestFlight for betas

## Windows (Tauri)

### Layout
```
windows/
  src-tauri/               # Rust shell
    src/main.rs
    tauri.conf.json
  src/                     # Loaded webview content (mirror of web app)
  tests/
```

Tauri wraps the web app; most UI changes happen in the web codebase, not here. Native bits (auto-update, microphone permission dialogs, system integration) live in `src-tauri/`.

## Web (Next.js — admin portal)

### Layout
```
web/
  app/                     # Next.js 14+ App Router
    (marketing)/           # Marketing pages (landing, pricing)
    (app)/                 # Logged-in app
    (admin)/               # Org admin portal
  components/
    DesignSystem/
  lib/                     # API client, auth wrappers
  tests/                   # Vitest + Playwright
```

- TypeScript, strict mode
- Tailwind for styling
- Shadcn/ui components where they fit
- API client generated from OpenAPI (`openapi-typescript-codegen`)

## Cross-platform design system

Shared tokens in `design-tokens.json`:

```json
{
  "color": {
    "bg":          "#0f1117",
    "surface":     "#1a1d28",
    "accent":      "#4f8ef7",
    "success":     "#4ade80",
    "warning":     "#f59e0b",
    "danger":      "#f87171",
    "purple":      "#a78bfa"
  },
  "radius": { "sm": 6, "md": 10, "lg": 14, "xl": 22 },
  "space":  { "xs": 4, "sm": 8, "md": 12, "lg": 16, "xl": 24, "2xl": 40 }
}
```

Generated platform-specific outputs via `style-dictionary`:
- `web/src/styles/tokens.css`
- `ios/DesignSystem/Tokens.swift`
- `android/app/src/main/res/values/tokens.xml` (when we ship Android)

## Pull request template

```markdown
## What
One-line summary.

## Why
Link to roadmap item (P0-1 / P1-3 etc.) or issue number.

## How
Key implementation choices. Call out anything non-obvious.

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests (if API changed)
- [ ] Manual smoke test on iOS/Web/etc.
- [ ] Screenshot (for UI changes)

## Risks
What could break? Rollback plan?
```

## What not to do

- **Don't swap libraries casually.** Changing FastAPI, SwiftUI, Tauri, or Postgres needs an ADR in `docs/adr/`.
- **Don't reintroduce Prep Week** (see PRICING.md history for why it was removed).
- **Don't hardcode pricing allocations.** Use constants from `services/pricing.py` (backend) or `Pricing` module (iOS).
- **Don't add new SDK integrations without reading the quarterly spend budget.** Third-party SDKs are a tax.
- **Don't ship without a test.** A feature without a test doesn't exist.
- **Don't bypass usage metering.** Every scoring call goes through `services/scoring.score(user, take)` which debits the ledger.
- **Don't log PII.** No email addresses, no transcript content, no audio URLs with tokens, in the log lines.

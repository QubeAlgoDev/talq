# Talq — Claude Code Orientation

You are working on **Talq**, a cross-platform AI practice studio for high-stakes speaking (panels, interviews, podcasts, analyst briefings, client calls). This file is read automatically on every Claude Code session start. Read it first.

## What Talq is, in one paragraph

Talq helps people rehearse Q&A-format speaking. The user records takes against specific questions; the AI scores four dimensions (delivery, structure, presence, recall) and produces named coaching cues ("tighten the middle", "hold the pause at 0:32"). Works for conference panelists, podcast guests, job interviewees, analyst briefings, and — the enterprise wedge — client-facing teams using it as a coaching loop with their managers.

## Platforms (explicit)

Talq is **not** an Apple-only product. Ship order:

1. **Backend** (Python/FastAPI + Postgres + Redis) — prerequisite for everything
2. **iOS + iPadOS** (Swift + SwiftUI) — highest ARPU, best review flywheel
3. **macOS** (multiplatform SwiftUI, shares code with iOS)
4. **Windows** (Tauri wrapper over web app, native later if justified)
5. **Android** (Kotlin + Jetpack Compose) — when EU/APAC pull appears
6. **Web** (already exists as prototype; becomes the admin portal + browser-access tier)

## Current state of this workspace

This folder contains a **web prototype** built in Cowork as a reference spec. It is not the production codebase. It is:

- `index.html` — marketing landing page
- `app.html` — working freemium prototype of the core flow (panels → questions → recorder → scoring)
- `upgrade.html` — pricing page with checkout stub
- `market.html` — auto-refreshed competitive intelligence dashboard
- `dev.html` — development tracking dashboard (what you are building)
- `assets/styles.css` — shared dark-theme design system
- `docs/*.md` — strategy, roadmap, architecture, API contract (read these before coding)

**When you start the real build**, create a fresh repo for the backend and iOS/macOS app. Use this prototype as visual + behavioral reference, not as code to port.

## Where to find what

| Topic | File |
|---|---|
| Product positioning, naming, wedge | [docs/STRATEGY.md](docs/STRATEGY.md) |
| Feature priorities P0–P3, dates | [docs/ROADMAP.md](docs/ROADMAP.md) |
| Pricing model, token allocations, BYO keys | [docs/PRICING.md](docs/PRICING.md) |
| System architecture, components | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Backend API endpoints + schemas | [docs/API-CONTRACT.md](docs/API-CONTRACT.md) |
| Code style, testing, PR expectations | [docs/CODING-CONVENTIONS.md](docs/CODING-CONVENTIONS.md) |
| Who uses Talq for what | [docs/USE-CASES.md](docs/USE-CASES.md) |
| Build plan, team, sequencing | [docs/BUILD-PLAN.md](docs/BUILD-PLAN.md) |
| Competitor landscape | [docs/MARKET-INTEL.md](docs/MARKET-INTEL.md) + `market.html` |

## How to pick up work

1. Read `docs/ROADMAP.md` for current priorities.
2. Open `dev.html` in a browser to see the live backlog, in-progress items, and test status.
3. Filter to P0 tasks that are unblocked. Pick one.
4. Before coding, skim the doc most relevant to the task (e.g. API-CONTRACT before writing an endpoint, STRATEGY before touching positioning copy).
5. Branch, implement, test, PR. One feature per PR. Keep PRs small enough to review in 15 minutes.

## Must-follow rules

1. **Never commit secrets.** No API keys, no `.env` files. Use a secret manager (1Password CLI, AWS Secrets Manager, Doppler).
2. **Every new endpoint ships with a test.** No exceptions. If the endpoint's behavior is not test-encoded, it doesn't exist.
3. **Pricing logic lives in one module.** Changing an allocation, rate limit, or tier must be a one-line change. See [docs/PRICING.md](docs/PRICING.md).
4. **No framework switches without a written ADR.** If you're tempted to replace the chosen stack (FastAPI, SwiftUI, Tauri, Postgres), open an Architecture Decision Record in `docs/adr/` first.
5. **Usage metering is not optional.** Every AI scoring call must debit the user's allocation through the single `usage.charge()` call path. No side channels.
6. **Respect the workspace folder.** This folder currently contains the web prototype and docs. New code goes in a sibling repo (`~/dev/talq-backend`, `~/dev/talq-ios`, etc.) — not inside this folder.
7. **Commits trace to the backlog.** Every commit on a feature branch references the roadmap item it advances — as a subject prefix (`[P0-briefing] extract transcript metadata`) or a `Refs:` trailer (`Refs: P1-auth-009`). No standalone `wip`, `fix`, or `updates` subjects. If the work isn't on the roadmap, add it to `docs/ROADMAP.md` first — don't sneak scope in through a commit. Full format in [docs/CODING-CONVENTIONS.md](docs/CODING-CONVENTIONS.md).

## Conventions you will see referenced

- **Takes** — one AI-scored recording attempt. The unit of metering.
- **Panel** — a named collection of questions (survives the rename from Panel Coach; it is the data model, not the product name).
- **Prep Week** — a dormant concept, removed in the simplified pricing. Don't reintroduce without reading `docs/PRICING.md`.
- **BYO keys** — Enterprise customers provide their own Claude/OpenAI/Gemini API keys; Talq proxies through their credentials and does not incur AI cost for those orgs.
- **P0/P1/P2/P3** — priority classes in the roadmap. P0 = ship this quarter. P3 = parked.

## Naming history (so you don't get confused reading old commits)

Panel Coach → Parla → **Talq**. Rebrand happened 2026-04-20. The localStorage migration chain in `app.html` (`panel_coach_app_v2` → `parla_app_v1` → `talq_app_v1`) is intentional. Don't remove the legacy keys.

## If you are stuck

1. Read the relevant doc in `docs/`.
2. Check `dev.html` — the task may already be blocked on a dependency.
3. Check the daily market-intel summary at the top of `market.html` — priorities may have shifted.
4. Still stuck: ask the human operator.

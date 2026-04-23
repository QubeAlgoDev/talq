# Talq — Repo Root

This is the real Talq monorepo. Per-area details live in their own CLAUDE.md files:

- `backend/CLAUDE.md` — FastAPI backend (primary code location today)
- `web/CLAUDE.md` — Next.js admin portal + marketing site
- `ios/CLAUDE.md` — Swift + SwiftUI multiplatform app (iOS + macOS)
- `cowork/CLAUDE.md` — Web prototype + docs workspace (dashboards, roadmap, strategy)

Future siblings will be `windows/`, `android/` — each with its own CLAUDE.md.

## Commit format — READ BEFORE YOU COMMIT

Every commit must reference a roadmap item or infra category. The commit-msg hook at `.githooks/commit-msg` rejects commits that don't.

**Two accepted shapes** (pick one per commit — don't combine):

1. Bracketed subject prefix (preferred for single-item commits):
   ```
   [P0-briefing] extract transcript metadata from upload handler
   ```
2. Conventional commit + `Refs:` trailer (preferred for multi-file refactors):
   ```
   feat(scoring): add recall dimension to rubric

   Implements the fourth scoring axis described in API-CONTRACT §3.2.

   Refs: P1-moderator
   ```

**Canonical tags** — all defined in [cowork/docs/ROADMAP.md](cowork/docs/ROADMAP.md):

- Feature tags: `P0-briefing`, `P0-comms`, `P1-interview`, `P1-moderator`, `P1-ios`, `P1-progress`, `P2-pricing-test`, `P2-live-call`, `P3-vr`, `P3-android`.
- Infra tags: `infra-backend`, `infra-auth`, `infra-billing`, `infra-usage`, `infra-docs`, `infra-dashboard`.

**Banned subjects:** bare `wip`, `fix`, `update`, `updates`, `more changes`, `address comments`, `cr`, `pr feedback`. If you addressed review, say which part: `fix(auth): handle expired token case from review  \n\nRefs: infra-auth`.

**Why this matters:** the daily dev dashboard (`cowork/dev.html`) auto-attributes commits to roadmap items using these tags. Untagged commits make the dashboard lie — see the 2026-04-21 refresh postmortem.

## Git setup (one-time, per clone)

```bash
git config --local commit.template .gitmessage
git config --local core.hooksPath .githooks
```

CI should reject PRs whose commit messages don't pass `.githooks/commit-msg` (the same script runs locally on commit and in CI).

## Where the rules live

- Broader conventions: [cowork/docs/CODING-CONVENTIONS.md](cowork/docs/CODING-CONVENTIONS.md)
- Roadmap (source of truth for feature tags): [cowork/docs/ROADMAP.md](cowork/docs/ROADMAP.md)
- Architecture: [cowork/docs/ARCHITECTURE.md](cowork/docs/ARCHITECTURE.md)
- API contract: [cowork/docs/API-CONTRACT.md](cowork/docs/API-CONTRACT.md)

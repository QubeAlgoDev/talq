# Talq — Roadmap

Live version with metric deltas lives in `market.html` (section ⑧ Delivery timeline). This file is the narrative companion — read before picking up a feature.

## Priorities (P0–P3)

### P0 · Ship this quarter

| ID | Commit tag | Feature | Target date | Why |
|---|---|---|---|---|
| P0-1 | `P0-briefing` | Briefing-doc → question extraction | 2026-05-05 | Zero-competitor moat. Activation lever. Promote to Free tier. |
| P0-2 | `P0-comms` | Comms-team enterprise positioning | 2026-06-02 | Revenue lever. Landing page + calculator + outbound motion. |

### P1 · Build this half

| ID | Commit tag | Feature | Target date | Why |
|---|---|---|---|---|
| P1-1 | `P1-interview` | Interview mode (panel template) | 2026-05-19 | Captures App Store "interview prep" search intent without rebrand. STAR rubric + JD paste-in. |
| P1-2 | `P1-moderator` | Moderator persona simulator | 2026-06-23 | Highest WTP feature. 4 archetypes (tough / skeptical / friendly / derailing). |
| P1-3 | `P1-ios` | Native iOS app | 2026-07-14 | BoldVoice proves the review flywheel. Unlocks mobile UX and App Store traffic. |
| P1-4 | `P1-progress` | Progress charts + cross-panel analytics | 2026-08-04 | Table-stakes for Pro retention. Already a stub; ship the real version. |

### P2 · Consider next quarter

| ID | Commit tag | Feature | Target date | Why |
|---|---|---|---|---|
| P2-1 | `P2-pricing-test` | Pricing test: Pro $9.99 → $11.99 | 2026-09-01 | ARPU lever. Run A/B only after iOS ships; elasticity is best when the product is clearly better. |
| P2-2 | `P2-live-call` | Live-call companion (Zoom/Teams/Meet) | 2026-09-22 | Gated. Different product shape. Revisit after iOS ships. |

### P3 · Parked

| ID | Commit tag | Feature | Why parked |
|---|---|---|---|
| P3-1 | `P3-vr` | VR mode | Hardware-gated, narrow TAM, orthogonal to core loop. Monitor only. |
| P3-2 | `P3-android` | Android | Build only when EU/APAC pull appears in analytics. |

### Infra / non-feature work (not on the priority ladder but still tagged)

| Commit tag | What it covers |
|---|---|
| `infra-backend` | Backend scaffolding, app factory, config, CI, Docker, migrations — anything not tied to a priced feature. |
| `infra-auth` | Clerk JWT, session mgmt, auth middleware. |
| `infra-billing` | Stripe / RevenueCat / webhooks plumbing. |
| `infra-usage` | Usage ledger, rate limiting, `services/usage.py`. |
| `infra-docs` | Doc edits, ADRs, conventions updates. |
| `infra-dashboard` | `cowork/` prototype and dashboard tooling. |

Rule: **every commit must carry exactly one tag** — either a feature tag (`P<n>-<slug>`) or an infra tag. The commit-msg hook (`.githooks/commit-msg`) enforces this. If the work doesn't fit any existing tag, add the roadmap row first, then commit.

## Platform build order

Shipping order matters more than feature order:

1. **Backend + auth + payments** (Q2 2026, ~6–8 weeks) — prerequisite for all apps
2. **iOS native** (~8–12 weeks) — highest ARPU and review flywheel
3. **macOS + Windows wrappers** (~3–4 weeks each, parallel) — ride on the backend
4. **Admin portal + SOC 2 prep** (parallel to above) — unlocks enterprise revenue
5. **Android** (only if analytics show pull)

## Dependencies

```
Backend auth ──┬─► Payments ──┬─► Web checkout
               │              └─► StoreKit + RevenueCat (iOS)
               ├─► Usage metering ──► AI scoring proxy ──► All clients
               └─► Admin portal ──► Enterprise + BYO keys

iOS app ───────┬─► Briefing upload (P0-1)
               ├─► Interview mode (P1-1)
               ├─► Moderator persona (P1-2)
               └─► Progress analytics (P1-4)

Comms enterprise (P0-2) depends on: admin portal + BYO keys + SOC 2 prep
```

## Ship definition

A feature is "shipped" when all of the following are true:

- Merged to `main` on the relevant repo
- Deployed to production (or released via App Store / Play / Microsoft Store)
- Test coverage unchanged or increased
- Observable in production metrics (tracked in `dev.html`)
- Timeline row in `market.html` updated from "In progress" to "Shipped"

The 14-day post-ship signal window begins at ship date. Rating Δ, Reviews Δ, and Pro conv Δ are measured and backfilled into the timeline by the daily scheduled task.

## How priorities get re-sorted

The daily market-intel task (`panel-coach-market-intel`, runs 7am local) can re-rank priorities when:

- A shipped feature underperforms target by >50% → demoted
- A new competitor enters a gap we were planning to fill → accelerate or reprioritize
- A major competitor funding/product announcement → reweigh enterprise vs consumer focus

When this happens, the task updates both `market.html` focus cards and this file. Check the "Generated" timestamp at the top of `market.html` to see when the last re-sort occurred.

# Talq — Build Plan

How the product gets built across all platforms. Companion to `ROADMAP.md` (what) and `ARCHITECTURE.md` (how technically).

## Platforms (explicit — this is multi-platform, not Apple-only)

| Platform | Status | Tech | Target ship |
|---|---|---|---|
| **Backend** | Prereq for everything | FastAPI + Postgres + Redis + R2 | Q2 2026 |
| **iOS / iPadOS** | Planned | Swift + SwiftUI | ~8–12 weeks after backend |
| **macOS** | Planned | Swift + SwiftUI (multiplatform) | +3–6 weeks after iOS |
| **Windows** | Planned | Tauri wrapper over web shell | +3–4 weeks (parallel with iOS) |
| **Web** (marketing + admin + browser app) | Prototype exists | Next.js 14+ for admin, current HTML for marketing | Ongoing |
| **Android** | Deferred | Kotlin + Jetpack Compose | When EU/APAC signal appears |

## Sequencing (not parallel — in order)

### Phase 1: Backend + auth + payments (Weeks 1–8)

**Why first:** Every client depends on it. Mobile apps cannot ship until this exists.

- Auth via Clerk (Sign in with Apple, Google, SAML)
- Core CRUD (panels, questions, takes)
- Scoring proxy (Claude Haiku default, Gemini fallback)
- Usage metering (the critical `usage_ledger` module)
- Billing skeleton (Stripe for web, RevenueCat prep for mobile)
- Audio upload pipeline (R2 presigned URLs)
- OpenAPI published at `/openapi.json`
- Deployed to Fly.io with CI/CD

### Phase 2: iOS native (Weeks 6–18, overlaps backend finalization)

**Why second:** Highest ARPU, biggest review flywheel, hardest to retrofit.

- Swift + SwiftUI, iOS 16+
- AVAudioEngine recorder (background + Bluetooth handling)
- Panels, dashboard, recorder screens
- StoreKit 2 + RevenueCat
- Sign in with Apple
- TestFlight beta → App Store submission

### Phase 3: macOS native (Weeks 14–20, shares code with iOS)

**Why third:** Multiplatform SwiftUI lets us ship 80% shared. Mac App Store + notarized direct-download DMG.

### Phase 4: Windows (Tauri wrap, Weeks 14–20 parallel)

**Why this approach:** Native Windows via WinUI is a separate C# engineering discipline. Tauri + the existing web shell ships in 3–4 weeks and gives 90% of the UX day one.

- Tauri 2.x (Rust shell)
- Microsoft Store listing + direct MSIX installer
- Code-signing cert ($200/yr)

### Phase 5: Admin portal + SOC 2 (Weeks 10–26, parallel)

**Why this order:** Unlocks enterprise revenue. Can run in parallel with mobile work once backend is stable.

- Next.js 14+ admin portal
- Seat management, SSO config, BYO keys UI
- Org analytics dashboard
- SOC 2 Type II audit via Vanta or Drata (~6 months, ~$30K)

### Phase 6: Android (Months 6+, only on signal)

**When:** If product analytics show EU/APAC signups > 20% of total. Kotlin + Jetpack Compose, mirrors iOS feature set.

## Team shape

### Minimum viable team (founder + 2)

- 1 **backend engineer** (Python/FastAPI strong)
- 1 **iOS engineer** (Swift + AVFoundation strong)
- Founder doing: product, design, sales, fundraising, admin portal (web skills suffice)
- Shared: QA, customer support, basic DevOps

**Ballpark:** $500K–$700K/year fully loaded.

### Target team by month 6

Add:
- 1 full-stack (admin portal, Windows Tauri, Android when needed)
- 1 designer (iOS HIG compliance, design system, marketing assets)
- 0.5 ops / SRE (when backend scales beyond basic Fly.io setup)

**Ballpark:** $900K–$1.2M/year.

### Claude Code as force multiplier

Realistically, with one engineer per platform + Claude Code running continuously, this timeline compresses 2–3×. Founder-plus-one can credibly ship the full Phase 1–4 in 5–6 months instead of 12. Phase 5 still needs a SOC 2 auditor (human), so the constraint there is calendar, not engineering.

## Costs (first-year)

### Infrastructure (non-payroll)

| Item | Cost |
|---|---|
| Fly.io (backend + Postgres) | $50–200/mo scaling with usage |
| Cloudflare R2 + CDN | $5–50/mo |
| Sentry + PostHog | $50–150/mo |
| Clerk (auth) | free up to 10K MAU, then ~$25/mo + $0.02/MAU |
| RevenueCat | free under $10K MTR |
| Stripe | 2.9% + $0.30 per transaction |
| Claude / OpenAI / Gemini | usage-based; budget $500–2000/mo early, scales with users |

### One-time

| Item | Cost |
|---|---|
| Apple Developer Program | $99/yr |
| Google Play Console | $25 (one-time, if/when Android ships) |
| Microsoft Partner Center | free for individuals, $99 for companies |
| Code-signing cert (Windows EV) | ~$200–500/yr |
| SOC 2 Type II (Vanta or Drata) | $20K–$35K total |
| Legal review (ToS, DPA, privacy policy) | $2K–$5K one-time |
| Trademark filing (USPTO, 2 classes) | $500–$1K |
| Business registration + accounting | $500–$2K depending on state |

**Total year-1 non-payroll:** roughly $35K–$60K.

## Gating questions before shipping

Ask before each phase ends:

- **End of Phase 1:** Can the backend handle 100 concurrent scoring requests? Is `usage_ledger` bulletproof?
- **End of Phase 2:** Does iOS TestFlight pass a 20-user beta without critical bugs? Does StoreKit flow work end-to-end?
- **End of Phase 3:** Does Mac app work offline-then-sync cleanly?
- **End of Phase 4:** Does Windows Defender SmartScreen trust our signed binary?
- **End of Phase 5:** Is SOC 2 Type II report issued? Do 2+ real enterprise customers want to sign?

## Risks and mitigations

| Risk | Mitigation |
|---|---|
| App Store Review rejects due to AI framing | Prepare detailed review notes; have a narrow "AI scoring" description; respond fast |
| AI provider outage mid-demo | Fallback chain: Claude → Gemini → degrade gracefully with user message |
| Scaling Postgres hits a wall | Design for read replicas from day 1; plan Citus or cloud-managed Postgres if needed |
| Swift engineer hard to hire | Consider contractor for iOS initial build if not immediately findable |
| Enterprise sales cycle is long (6+ months) | Don't depend on enterprise revenue for runway; use it as upside |

# Talq — System Architecture

## High-level shape

```
┌─────────────────────────────────────────────────────────────────┐
│                         Clients                                  │
│  iOS (Swift)   macOS (Swift)   Windows (Tauri)   Web (React)    │
│      Android (Kotlin, later)                                     │
└───────────────────────┬─────────────────────────────────────────┘
                        │ HTTPS, JSON, Bearer tokens
┌───────────────────────▼─────────────────────────────────────────┐
│                      API Gateway                                 │
│            Rate limiting · Auth verification                     │
└───────────────────────┬─────────────────────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────────────────────┐
│                   Backend (FastAPI)                              │
│                                                                  │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────────────────┐│
│  │  Auth    │ │ Panels   │ │ Scoring  │ │ Usage & Billing    ││
│  │  (Clerk) │ │ CRUD     │ │ Proxy    │ │ (RevenueCat+Stripe)││
│  └──────────┘ └──────────┘ └──────────┘ └────────────────────┘│
│       │            │             │              │                │
│       ▼            ▼             ▼              ▼                │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │         Postgres · Redis · S3/R2 storage                 │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                │                                 │
└────────────────────────────────┼─────────────────────────────────┘
                                 │
                                 ▼
                    ┌──────────────────────────┐
                    │  AI Providers            │
                    │  Claude (default)        │
                    │  Gemini (budget fallback)│
                    │  OpenAI (voice / Whisper)│
                    │  Customer BYO keys (Ent) │
                    └──────────────────────────┘
```

## Stack choices (locked)

| Layer | Choice | Why |
|---|---|---|
| Backend | FastAPI (Python 3.11+) | Shares language with existing analysis worker; async; clean type hints |
| ORM | SQLAlchemy 2.0 + Alembic | Standard; safe migrations |
| DB | Postgres 15+ (Supabase or managed RDS) | Relational fits the data model |
| Cache / queue | Redis (Upstash or managed) | Rate limiting, session state, short job queue |
| Object storage | Cloudflare R2 or AWS S3 | Audio takes, generated exports |
| Auth | Clerk | Buy, don't build. Sign in with Apple, Google, SAML/OIDC for Enterprise |
| Payments (web + ent) | Stripe | Industry standard |
| Payments (mobile) | RevenueCat → StoreKit/Play Billing | Normalizes IAP across platforms |
| Observability | Sentry + PostHog | Errors + product analytics |
| Transcription | OpenAI Whisper (default), ElevenLabs (voice synthesis) | Good cost/quality |
| Scoring | Anthropic Claude Haiku (default), Gemini Flash (fallback), Sonnet (premium) | Routed by tier |
| Hosting | Fly.io (app) · Cloudflare (CDN + R2) | Affordable, fast, global |
| iOS/macOS | Swift + SwiftUI, multiplatform | Native, one codebase for two platforms |
| Windows | Tauri (Rust shell + webview loading the web app) | Ship fast, 90% UX parity day one |
| Android (later) | Kotlin + Jetpack Compose | Native, matches iOS feature set |
| Web (existing) | Vanilla HTML/CSS/JS currently; migrate to Next.js for admin portal | Keep prototype; build admin in Next |

## Core data model

```
users
  id (uuid)
  email
  auth_provider_id
  plan ('free'|'pro'|'enterprise')
  trial_started_at
  org_id (fk, nullable)
  created_at

orgs (enterprise)
  id
  name
  sso_config
  byo_keys_config (encrypted)
  seat_limit
  created_at

memberships
  user_id, org_id, role ('owner'|'admin'|'member')

panels
  id
  user_id
  org_id (nullable, for shared briefings)
  name
  event
  created_at

questions
  id
  panel_id
  position (int)
  text
  reference (markdown)

takes
  id
  question_id
  user_id
  started_at
  duration_sec
  audio_s3_key
  transcript_text
  scores (jsonb: { delivery, structure, presence, recall })
  feedback (text)
  coaching_cues (jsonb: array of strings)
  model_used
  cost_usd

usage_ledger (critical — every AI call writes here)
  id
  user_id
  take_id
  event_type ('scoring'|'transcription'|'extraction')
  allocation_type ('trial'|'monthly'|'booster'|'byo')
  tokens_in, tokens_out
  cost_usd
  created_at

subscriptions
  id
  user_id
  provider ('stripe'|'revenuecat'|'enterprise')
  plan
  period_start, period_end
  status
  external_id

boosters (one-time IAPs)
  id
  user_id
  amount_takes (500)
  purchased_at
  valid_until
  takes_remaining
```

## Request flow: "Record and score a take"

```
1. Client records audio locally
2. Client uploads audio → POST /takes (multipart or presigned S3)
3. Backend stores audio in R2, creates takes row with status='transcribing'
4. Backend enqueues transcription job
5. Worker picks up job, calls Whisper, writes transcript to takes.transcript_text
6. Worker calls scoring model (Claude Haiku default):
    - Writes usage_ledger row (debits user allocation)
    - On failure (rate limit, model outage), falls back to Gemini Flash
    - Writes scores, feedback, coaching_cues to takes row
7. Backend emits websocket or poll-response with scored take
8. Client renders scores + cues
```

**Critical:** usage_ledger is the single point of truth for allocation. Every scoring call is debited before the model call is made. If the model call fails, the charge is reversed in the same transaction.

## Auth flow

- Client calls Clerk SDK → gets JWT
- Client sends `Authorization: Bearer <jwt>` on every request
- Backend verifies JWT against Clerk's public key, extracts user_id
- For enterprise, backend checks org membership + role

Sign in with Apple is required by App Store Review when any other login exists. Clerk provides it.

## Payment flow

**Consumer (Pro upgrade via iOS):**
1. Client calls StoreKit 2 → Apple purchase flow
2. On success, client reports receipt to RevenueCat
3. RevenueCat webhook fires → backend updates `subscriptions` and `users.plan`

**Consumer (Pro upgrade via web):**
1. Client calls Stripe Checkout
2. On success, Stripe webhook fires → backend updates `subscriptions` and `users.plan`

**Enterprise:**
1. Admin portal → Stripe invoice-based billing
2. Seats provisioned via admin portal
3. BYO keys configured via admin portal → encrypted and stored

## Scoring model routing

```python
def pick_model(user, prefer=None):
    if user.org and user.org.byo_keys_config:
        return ('byo', user.org.byo_keys_config.preferred_model)
    if prefer == 'premium' and user.plan in ('pro', 'enterprise'):
        return ('claude-sonnet-4-6', None)
    return ('claude-haiku-4-5-20251001', None)  # default
```

Fallback chain on rate-limit / outage: Claude → Gemini Flash → fail soft with user message.

## Rate limiting

Redis token bucket per user_id.

```
free:    6 takes/min, 10 takes/day
pro:     6 takes/min, 80 takes/day (soft; logs anomaly)
ent:     6 takes/min, custom per-org
booster: resets daily cap for the duration of the booster
```

## Observability

Every backend request emits:
- Sentry error capture on 5xx
- PostHog event on key actions (signup, first take, upgrade, cap hit, booster purchase)
- Structured log line (json) with user_id, endpoint, latency_ms, model_used, cost_usd

## Security baseline

- All traffic HTTPS, HSTS enabled
- Audio files signed URLs, 1-hour expiry
- Transcripts and scores never logged with PII
- BYO keys encrypted at rest (AWS KMS or equivalent)
- SOC 2 Type II audit starts when we hit ~20 paying enterprise customers

## Backup & disaster recovery

- Postgres: daily snapshot + continuous WAL to S3
- R2 audio: versioning on
- Restore RPO target: 1 hour
- Restore RTO target: 4 hours

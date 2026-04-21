# Talq — Backend API Contract

Base URL: `https://api.talq.app` (production), `http://localhost:8000` (dev)

All endpoints require `Authorization: Bearer <clerk_jwt>` unless marked `[public]`.

All responses are JSON. Errors follow RFC 7807 problem+json where possible.

## Conventions

- IDs are UUIDs (v7 for takes; v4 for everything else)
- Timestamps are ISO 8601 UTC
- Money fields are integer cents
- Audio uploads use multipart/form-data; downloads are presigned S3 URLs

## Auth

```
POST /auth/exchange     [public]
  Body: { "clerk_token": "..." }
  200:  { "user": User, "token": "..." }

GET  /auth/me
  200:  { "user": User, "plan": "free|pro|enterprise", "usage": UsageSummary }
```

## Panels

```
GET    /panels
  200:  [{ id, name, event, created_at, questions_count, best_avg_score }]

POST   /panels
  Body: { "name": "AI Governance", "event": "SXSW 2026" }
  201:  { id, name, event, created_at, questions: [] }

GET    /panels/:id
  200:  Panel (with embedded questions and best takes)

PATCH  /panels/:id
  Body: { "name"?: "...", "event"?: "..." }
  200:  Panel

DELETE /panels/:id
  204
```

## Questions

```
POST   /panels/:id/questions
  Body: { "text": "How do you govern agent autonomy?", "reference": "• ..." }
  201:  Question

GET    /panels/:id/questions/:qid
  200:  Question (with embedded takes)

PATCH  /panels/:id/questions/:qid
  Body: { "text"?, "reference"? }
  200:  Question

DELETE /panels/:id/questions/:qid
  204
```

## Takes (core flow)

```
POST   /questions/:qid/takes/upload-url
  200:  { "upload_url": "https://r2.signed...", "take_id": "..." }

POST   /takes/:id/finalize
  Body: { "duration_sec": 72 }
  200:  { take_id, status: "transcribing" }

GET    /takes/:id
  200:  Take
  (status = "transcribing" | "scoring" | "completed" | "failed")

GET    /takes/:id/events  [SSE / websocket]
  Event stream: { event: "status_change", status: "scoring" }
                { event: "completed", take: Take }
```

Scoring happens automatically after upload. Clients should subscribe to the events stream or poll `GET /takes/:id` until `status === "completed"`.

### Take shape

```json
{
  "id": "018f2a...",
  "question_id": "...",
  "user_id": "...",
  "duration_sec": 72,
  "transcript_text": "AI governance is really three conversations...",
  "audio_url": "https://r2.signed/..",  // 1-hour signed
  "scores": {
    "delivery": 88,
    "structure": 82,
    "presence": 91,
    "recall": 78
  },
  "feedback": "Strong opening. Tighten the governance model transition before the close.",
  "coaching_cues": [
    "Open with the counterintuitive claim — you earned attention faster when you did on take two.",
    "The three-layer frame lands, but name each layer once more in the close.",
    "Drop the \"honestly\" filler around the 45-second mark."
  ],
  "model_used": "claude-haiku-4-5-20251001",
  "created_at": "2026-04-20T14:32:17Z"
}
```

## Briefings (P0-1)

```
POST   /briefings/upload
  Body: multipart file (.md, .txt, .pdf, .docx)
  200:  { briefing_id, status: "extracting" }

GET    /briefings/:id
  200:  { status, extracted_panel: { name, event, questions: [...] } }

POST   /briefings/:id/accept
  Body: { "panel_name"?, "event"? }  (optional overrides)
  201:  { panel: Panel }  (creates panel + questions from extraction)
```

## Usage & limits

```
GET    /usage/current
  200:  {
           "plan": "pro",
           "period_start": "...",
           "period_end": "...",
           "takes_used": 342,
           "takes_included": 500,
           "takes_remaining": 158,
           "daily_used": 12,
           "daily_cap": 80,
           "boosters_active": 0,
           "rate_limited_until": null
         }
```

All scoring endpoints return 402 (Payment Required) with a standardized body when over-limit:

```json
{
  "type": "https://talq.app/errors/usage-limit",
  "title": "Monthly allocation reached",
  "detail": "You've used all 500 takes for this month. Add 500 more for $9.99 or wait 4 days until reset.",
  "reset_at": "2026-05-01T00:00:00Z",
  "booster_offered": { "sku": "pro_booster_500", "price_cents": 999 }
}
```

## Billing

```
GET    /billing/plan
  200:  { plan, status, period_end, will_renew }

POST   /billing/checkout    [web only]
  Body: { "tier": "pro_monthly" | "pro_annual" }
  200:  { "stripe_checkout_url": "..." }

POST   /billing/booster    [consumer]
  Body: { "sku": "pro_booster_500" }
  200:  { "checkout_url": "..." }  # or IAP receipt pattern on mobile

POST   /billing/cancel
  200:  { status: "active_until", period_end }
```

## Enterprise (org endpoints)

All require org role `owner` or `admin`.

```
GET    /orgs/:id
GET    /orgs/:id/members
POST   /orgs/:id/members        # invite
DELETE /orgs/:id/members/:uid

GET    /orgs/:id/usage          # aggregated
GET    /orgs/:id/byo-keys
PUT    /orgs/:id/byo-keys
  Body: { "claude_api_key"?, "openai_api_key"?, "gemini_api_key"?, "preferred_model"? }

GET    /orgs/:id/briefings     # shared org briefings
POST   /orgs/:id/briefings

GET    /orgs/:id/analytics
  200:  { speakers, takes, avg_scores_by_dimension, trending, ... }
```

## Webhooks (inbound)

```
POST   /webhooks/stripe        [no auth, verified via signature]
POST   /webhooks/revenuecat    [verified via shared secret]
POST   /webhooks/clerk         [verified via svix signature]
```

## Status & health

```
GET    /health    [public]
  200:  { "status": "ok", "version": "...", "git_sha": "..." }

GET    /version   [public]
  200:  { "api_version": "1", "build": "..." }
```

## OpenAPI

The FastAPI app auto-generates OpenAPI at `/openapi.json` and Swagger UI at `/docs`. Keep all endpoints typed with Pydantic; do not rely on hand-written API docs.

## Versioning

API is unversioned until first breaking change. When breaking, introduce `/v2/` prefix. Never break `/v1/` endpoints that mobile clients depend on (App Store users can't be forced to upgrade).

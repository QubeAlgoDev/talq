# Talq — Pricing & Usage Metering

This file is the single source of truth for pricing. Any change to allocations, tiers, or rate limits must be made here AND in the pricing module of the backend (`backend/app/pricing.py`). They must never drift.

## Three tiers, one sentence each

| Tier | Price | Promise |
|---|---|---|
| **Free** | $0 | 14-day trial · 20 AI-scored takes total |
| **Pro** | $9.99/mo (or $96/yr, 20% off) | Unlimited panels + 500 AI takes/month |
| **Enterprise** | Custom (annual, 10-seat min) | Bring your own AI keys · SSO · admin · SOC 2 |

## Canonical allocation rules

Store as constants. Do not hardcode elsewhere.

```python
# backend/app/pricing.py
FREE_TRIAL_DAYS       = 14
FREE_TOTAL_TAKES      = 20
FREE_DAILY_CAP        = 10    # even within trial, prevents same-day burn

PRO_TAKES_PER_MONTH   = 500
PRO_DAILY_SOFT_CAP    = 80    # absorbs natural event-prep spikes
PRO_RATE_LIMIT_PER_MIN = 6

ENTERPRISE_MODE       = "byo_keys"  # customer provides API keys
ENTERPRISE_RATE_LIMIT_PER_MIN = 6    # same bot-protection baseline
```

## Unit economics (why these numbers)

Per-take cost, approximate 2026 pricing:

| Stack | Whisper + scoring model | Cost/take |
|---|---|---|
| Premium (Claude Sonnet) | $0.006 + $0.013 | ~$0.019 |
| Balanced (Claude Haiku) | $0.006 + $0.004 | ~$0.010 |
| Budget (Gemini Flash) | $0.006 + $0.0005 | ~$0.0065 |

**Default routing:** Haiku for all tiers below Enterprise (best quality-per-dollar). Sonnet available as an Enterprise admin toggle or Pro add-on.

**Pro margin check:** 500 takes × $0.010 = $5 AI cost on $9.99 revenue → 50% GM before infra/support. Healthy.

**Worst-case Pro user:** hits the 80/day soft cap for 30 days → 2,400 takes → $24 AI cost → deeply negative. The 80/day cap is soft; hitting it 3 days in a row triggers a manual review flag (anomaly detection), not an instant block.

## When a user hits the Pro cap

Single in-product prompt:

> "You've run 500 AI-scored takes this month — more than 98% of Pro users. Add 500 more for $9.99, or wait [N] days until reset."

Two buttons: **"Add 500 takes"** (one-time IAP, $9.99) and **"Wait until reset"**. Nothing else. No token-pack grid.

## Enterprise (BYO keys)

- Customer supplies Claude, OpenAI, and/or Gemini API keys through the admin portal
- Keys encrypted at rest (AWS KMS or equivalent)
- Talq proxies scoring calls through customer keys
- Talq has zero AI cost on Enterprise seats → gross margin ~92%
- Customer gets: their data retention policy, their DLP, their audit trail
- Seat pricing: quoted per customer, typically $18–$35/seat/mo depending on SSO/admin features

## Abuse guardrails

Invisible to honest users:

- **Rate limit:** 6 takes/min across all tiers (bot protection, not user-facing)
- **Free daily cap:** 10 takes/day (prevents burning 20 takes in one sitting)
- **Pro soft cap:** 80 takes/day (absorbs event-prep spikes, flags for anomaly review beyond)
- **Account-sharing ToS clause:** one human per seat — enforcement via device fingerprinting + concurrent session limits
- **Churn-arbitrage prevention:** Pro users who cancel and rejoin within 90 days do not get their monthly allocation reset (tracked on user account, not billing)

## Booster pack (cap-exceeded flow)

One-time IAP: **$9.99 → 500 additional takes**, valid for the remainder of the current billing month. That's it. No pack grid.

## What changed from prior drafts

The pricing model went through several iterations — recorded here so Claude Code doesn't regress.

1. **v1:** Pro unlimited takes. **Rejected:** gross-margin leak for heavy users.
2. **v2:** 150 takes/mo + $4.99/$9.99/$19.99 pack grid. **Rejected:** pack grid too complex, 150 felt stingy.
3. **v3:** 300 takes/mo + "Prep Week" (unlimited 7 days, 1×/month) + packs. **Rejected:** Prep Week was an abuse window — a scripted user could run 10K takes in the 7 days.
4. **v4 (current):** Flat 500/mo + 80/day soft cap + single $9.99 booster. Simple. Hard to game.

**Do not reintroduce Prep Week** without written analysis in `docs/adr/` covering the abuse vector fix.

## Enterprise pricing notes

These are internal guidelines — never published. Use in sales conversations:

- Floor: $18/seat/mo (10 seats = $1,800/yr minimum contract)
- Typical SMB: $22/seat/mo (20–50 seats, basic SSO, shared briefings)
- Typical mid-market: $28/seat/mo (50–200 seats, SCIM, admin analytics, coaching program)
- Large enterprise: $35/seat/mo and up (custom terms, on-prem scoring option, dedicated CSM)
- Annual commit only. 10-seat minimum.
- All tiers include BYO keys option at no extra charge.

## Legal

- **Apple App Store IAP:** 15% (small business program) or 30% on StoreKit purchases
- **Google Play Billing:** same rates
- **Stripe (web + enterprise):** 2.9% + $0.30 per transaction
- **RevenueCat:** normalizes IAP across platforms; free under $10K/mo MTR, then ~1% of tracked revenue

Always route enterprise payments through Stripe, never App Store IAP. App Store IAP is for consumer Pro only.

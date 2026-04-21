# Talq — Market Intelligence

Summary of the competitive landscape. The **live, auto-refreshed version** is at `market.html` and is updated every morning at 7:02 local by the scheduled task `panel-coach-market-intel`.

This file is the human-readable Markdown summary for Claude Code to ingest when making product decisions.

## Category leaders (2026 snapshot)

| Company | Position | Signal | Weakness vs Talq |
|---|---|---|---|
| **Yoodli** | Category leader — AI roleplay for enterprise sales/leadership | $300M valuation, 900% YoY ARR, Google/Snowflake/Databricks customers | Generic, not tuned to panel Q&A format |
| **BoldVoice** | Accent training | 5M+ downloads, 70K App Store reviews @ 4.8★, $10M+ ARR | Accent-only, no presentation coaching |
| **VirtualSpeech** | VR + online soft-skills training | 550K users in 130+ countries | Needs VR headset for best UX, not panel-focused |
| **Poised** | Real-time coaching during live meetings | 800+ meeting-platform integrations | Reacts during calls, doesn't help with prep |
| **Orai** | Consumer speech app | $4.86M raised, cheap ($3.33/mo annual) | No panel format, bugs in recent reviews |
| **Speeko** | Apple App of the Day speech coach | Apple-featured, mixed reviews | Users flag high price for depth offered |
| **PitchVantage** | Enterprise + EDU simulator with 3D audiences | ~$150/user/6mo corporate | Heavyweight, no mobile app |
| **Google Interview Warmup** | Free interview Q&A tool | Free, Google distribution | Interview-only, shallow feedback, no history |
| **Ummo** | Filler-word counter (one-time $1.99) | Stable install base | Fillers only, no scoring dimensions |
| **Toastmasters Pathways** | Membership curriculum | Global chapters | Requires membership, no standalone app |

## Pricing benchmark (annual-billing effective $/mo)

```
Ummo                    $0.17  ← long-tail outlier
Google IW               $0.00  ← free
Orai                    $3.33  ← budget tier
Speeko                  $7.49
Talq Pro                $8.00  ← us, 44% under median
Yoodli                  ~$12
BoldVoice               $12.50
Poised                  $13
VirtualSpeech           ~$25
PitchVantage            ~$25
```

**Median Pro tier: $17.99/mo.** Talq Pro at $8/mo (annual) sits 44% below median, giving pricing power if we want to raise to $11–12 after shipping iOS.

## Feature matrix — where we lead

Only capabilities where Talq is the only ✓:

1. **Panel Q&A format (multi-question session)** — our defensible moat
2. **Question extraction from briefing docs** — zero competitor has this
3. **Per-question take history with best-take surfacing** — most only score single takes

## Feature matrix — where we trail

Investment candidates, in roadmap priority order:

1. **Live meeting coach** — Poised, Yoodli (low priority for us; different product shape)
2. **AI roleplay with personas** — Yoodli, VirtualSpeech (moderator persona simulator P1-2 closes this)
3. **Native iOS app** — 6 of 10 rivals ship native iOS (P1-3)
4. **Progress charts and analytics** — most competitors have this; our version is a stub (P1-4)
5. **SSO / SCIM / SOC 2** — Yoodli, VirtualSpeech, PitchVantage all have it at enterprise (Phase 5)
6. **VR mode** — VirtualSpeech only (parked, P3)

## User sentiment themes (from reviews)

### What users love

1. **Real-time feedback during live calls** (Poised, Yoodli)
2. **AI personas that push back** (Yoodli, PitchVantage)
3. **Sub-$10 annual pricing** (Orai, Speeko annual)
4. **Polished mobile UX** (BoldVoice, Speeko)
5. **Phoneme-level / specific coaching** (BoldVoice)

### What users complain about

1. **Generic, not role-tailored** (Yoodli, Orai) — users want tools tuned to format
2. **"How" not "what"** — most score delivery, few help structure the answer
3. **Expensive for what you get** (Speeko, Orai) — price sensitivity high on $20+ tools
4. **Bugs and processing lag** (Orai, Yoodli)
5. **Weak prep/briefing workflow** — no competitor lets you drop a brief and get a practice plan

## Gaps Talq should attack

1. **Panel-native workflow is uncontested.** Extend lead.
2. **Briefing-doc → questions** is a zero. P0 ship.
3. **Comms-team enterprise positioning** is vacant. P0.
4. **Moderator-persona roleplay** is undercooked — nobody simulates a named moderator archetype. P1.
5. **On-device scoring** is $0 competitor coverage. Enterprise differentiator via BYO keys.

## Daily refresh loop

The scheduled task `panel-coach-market-intel` runs every morning at 7:02 local time. It:

- Re-scans each competitor via WebSearch for pricing, rating, funding, feature changes
- Regenerates `market.html` with updated numbers
- Advances the delivery timeline (swim-lane + table) — ships land, planned dates slide, priorities re-sort on >50% underperformance
- Updates this file if any major structural shift happens (e.g., new competitor enters, major acquisition)

**When you see data drift between this file and `market.html`, trust `market.html`** — it's the live version. Update this file in the same PR if the delta is material.

## Run log

### 2026-04-21

Material changes (10 competitors scanned):

- **Yoodli Pro price cut from ~$12 to $8/mo (annual billing).** Most significant move of the scan. Yoodli now matches Talq Pro exactly. Advanced tier at $20/mo unchanged. Price-led differentiation against the category leader is gone; feature-led moat (panel format, briefing extraction) is now carrying all the weight. Sources: [Yoodli Pricing](https://yoodli.ai/pricing), [PulseSignal](https://getpulsesignal.com/pricing/yoodli), [Research.com](https://research.com/software/reviews/yoodli). Recommendation: defer the $9.99 → $11.99 pricing test (Priority 7) until the briefing-doc workflow and iOS app ship.
- **VirtualSpeech user base: 550K → 650K (125+ countries).** Steady growth, not alarming. Updated competitor table.
- **Toastmasters Pathways Vintage Paths launched Apr 14, 2026** — Basic Training (1943 Smedley content) + The Communication Series: Entertaining + Storytelling. Nostalgia content, not a competitive threat. Updated row.
- **Speeko shipped Content Feedback + List exercises.** First meaningful "what you say" (not just "how") feature on Speeko. Still well short of Talq's 4-dimension scoring but worth watching — Speeko inching toward structure coaching.
- **BoldVoice versions 3.7.0 (iOS, Apr 1), 3.7.2 (iOS, Apr 8), 3.6.7 (Android, Apr 6).** Routine. No new features surfaced.

Noted but not surfaced:

- **Wellspoken** — new AI speaking-coach app by a 23-year-old founder, self-funded, profitable. Not yet material; monitor for traction. Not adding to tracked list this run.
- **Google AI Edge "Eloquent" dictation app** (Apr 8 launch) — offline transcription + filler-word removal. Not a speaking coach, but the filler-word-removal capability is adjacent. Keep on watch.
- Yoodli $40M Series B confirmed (Dec 2025) — already reflected in dashboard; tightened KPI copy.

No material moves from Orai, Poised, PitchVantage, Ummo, Google Interview Warmup.

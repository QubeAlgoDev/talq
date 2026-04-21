# Talq — Strategy

## One-liner

A cross-platform AI practice studio for high-stakes Q&A speaking. Record a take, get four-signal scoring and specific coaching cues, rehearse until you land it.

## The wedge

Every competitor treats speaking as a monologue — TED-talk coaching, sales-pitch practice, interview prep. Nobody treats **rapid-fire Q&A as a distinct format**. Talq owns that format end-to-end:

- Panel Q&A (conference moderator + 3–5 panelists)
- Podcast interviews (host-driven conversation)
- Job interviews (STAR-formatted answers)
- Analyst & media briefings (hostile / probing questions)
- Client-facing reps (CS, sales, RM discovery calls)

The unifying shape: **short, structured answers given under pressure to a questioner.** Talq is the practice loop for that shape.

## Naming decision

Final name: **Talq**. History:

1. **Panel Coach** (original) — descriptive, accurate, but boxed us into one format
2. **Parla** (rejected 2026-04-20) — already used by an existing App Store app
3. **Talq** — short, tech-flavored, Q-substitution aids trademark, no known App Store collision at time of selection

**Before public launch, verify:** App Store exact-match search, USPTO TESS class 9 + 42, and `.com` / `.ai` / `.app` domain availability.

## Positioning against the market

See `MARKET-INTEL.md` and `market.html` for the full 10-competitor analysis. Short version:

- **Yoodli** ($300M valuation, 900% YoY) — generic AI roleplay for enterprise sales. We take the Q&A slice they don't specialize in.
- **BoldVoice** ($10M+ ARR, 5M downloads) — accent training. Adjacent but narrow.
- **Poised** — live meeting coach. Different product shape (ambient vs. deliberate practice).
- **Orai, Speeko** — consumer speech apps. Generic delivery coaching.
- **VirtualSpeech** — VR training, enterprise and EDU. Narrow + hardware-gated.
- **PitchVantage** — enterprise simulator. Similar positioning to us on enterprise, but generic format.

**Our differentiators:**

1. **Panel-native workflow.** Multi-question session, 60–90s answer pacing, best-take per question — nobody else does this.
2. **Briefing-doc extraction.** Drop an event brief, get the likely questions. Zero competitor has this.
3. **Comms-team enterprise lane.** Targeting VP Comms buyers, not sales enablement. Unowned.
4. **Dedicated AI coaching cues.** Named next-moves ("lead with the outcome"), not just numeric scores.

## Enterprise thesis

The comms-team enterprise story is the highest-margin play:

> VP of Communications coordinates 20 speakers across 30 events a year. Every event is a panel, interview, analyst briefing, or media appearance. Today that comms leader manages prep via a patchwork of media coaches ($4K/event), calendar invites, shared docs, and hope. Talq replaces the patchwork with a single coaching platform for their executive bench.

Adjacent enterprise: **client-facing teams** (CS, sales, RM) use Talq as a weekly coaching loop — rep records, AI scores, manager reviews in 1:1, rep rehearses cues before next client call. This expands the TAM by an order of magnitude.

## The three compounding moves (priority order)

1. **Ship briefing-doc extraction to Free tier** (P0, due May 5) — activation lever, nobody else has it
2. **Own the comms-team enterprise lane** (P0, due Jun 2) — revenue lever, zero-competitor positioning
3. **Ship native iOS** (P1, due Jul 14) — unlocks the App Store review flywheel (BoldVoice proves 4.8★ / 70K reviews is achievable)

Everything else supports or derisks these.

## What we're deliberately not doing

- **VR** — hardware-gated, narrow TAM. Monitor; do not build this year.
- **Live meeting coach** — different product shape (ambient vs. deliberate). Revisit after iOS ships.
- **Interview-only positioning** — rejected. The name stays abstract (Talq) so we can address any Q&A format, and the moat is panel-native workflow specifically.
- **Freemium generosity** — Free tier is a 14-day AI trial, not forever-free. AI costs real money; free unlimited is a gross-margin leak.

## Values this implies for product decisions

1. **Clarity over generosity** in pricing. Users should understand what they're buying in 10 seconds.
2. **Enterprise takes priority** over consumer scale when trade-offs appear. Enterprise ARPU is 30–100×.
3. **AI transparency** is a feature. Tell users what model they're on, what their allocation is, what they used. Differentiates us from rivals who obfuscate cost.
4. **Panel-native** is the identity. When tempted to generalize ("we also do X"), always frame X as "same Q&A engine, tuned for X".
5. **Ship fast, revise fast.** Small PRs, tight iterations, daily market-intel feedback loop via `market.html`.

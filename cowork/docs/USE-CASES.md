# Talq — Use Cases

Detailed spec of who uses Talq for what. Keep in sync with the Use Cases section on `index.html`.

## Featured (enterprise): Client-facing teams

**Audience:** Customer Success, Sales, Relationship Managers, Solutions Engineers.

**Scenario:** Client-facing reps run question-led conversations all day (discovery, QBRs, onboarding, renewals). The quality of those conversations directly drives retention and expansion. Today, coaching is done ad-hoc: a manager joins a call occasionally, or reps rely on recorded call review tools that don't offer structured feedback.

**Talq's role:**

1. **Rep records** a practice take against a discovery template, or uploads an actual client call recording.
2. **AI scores** the four dimensions and emits named coaching cues ("open with the outcome", "hold the pause at 0:32").
3. **Manager reviews** the take alongside the AI cues in their next 1:1. Replaces "how do you think it went?" with specific, shared reference.
4. **Rep rehearses** against cues before the next client call. Loop compounds.

**Desired outcomes (measurable):**

- New-hire ramp time cut by 30–50%
- Manager coaching quality (tracked via employee surveys or rubric-scored 1:1 recordings) lifts 2×+
- Objection-handling consistency across the team

**Product implications:**

- Org-level "call templates" (panels) shared across the team
- Manager view: see all reports' recent takes, comment
- Integration later: Zoom/Gong call import (not P0)
- This is the **enterprise buyer persona's** primary pain

## Conference panelists

**Audience:** Executives, analysts, researchers, founders speaking on panel stages.

**Scenario:** Moderator asks 4–6 questions in 20 minutes. Each answer must land inside 60–90 seconds. No teleprompter. Nothing to hide behind.

**Talq's role:** Drop the event brief → extract likely questions → rehearse each question with 90-second pacing → dashboard shows which question still needs work before the green room.

**Desired outcome:** Walk into the room with every answer pre-rehearsed, pacing calibrated, best take saved per question.

**This was the original product wedge — still the flagship use case and the defensible moat.**

## Podcast and media guests

**Audience:** Authors, execs on launch tours, thought leaders promoting a book/product.

**Scenario:** Host has five prepared questions and will likely ask one you didn't plan for. You want to rehearse the five and have a bridge ready for the sixth.

**Talq's role:**

- Practice the known questions
- Moderator persona simulator (P1-2) throws a surprise question; rehearse the pivot
- Coaching cue: "bridge back to your message in three sentences"

## Job interview candidates

**Audience:** Job seekers preparing for mid-to-senior interviews.

**Scenario:** Interview prep is the largest adjacent TAM. STAR-formatted answers, 20+ potential questions, 2–5 minute pacing.

**Talq's role:**

- Paste in the JD → extract likely interview questions
- STAR rubric on scoring
- 2-minute target pacing (different from panel's 90s)
- Practice until every answer lands

**Implementation note:** This is **"Interview mode"** — a panel template, not a separate product. Same engine, different defaults. See `ROADMAP.md` P1-1.

## Executive comms teams (enterprise)

**Audience:** VPs of Comms, Chief Marketing Officers coordinating executive speaking programs.

**Scenario:** A comms leader has 20 executives on a speaker bench across 30 events/year. Today they wrangle prep via calendar invites, shared Google Docs, $4K/event media coaches, and hope.

**Talq's role:**

- Shared briefing library across the team
- Standardized AI scoring rubric
- Admin analytics: "Which execs are rehearsed? Who needs more reps before Monday?"
- Manager view for each exec's talking points
- Replaces the patchwork with one platform

**Revenue driver:** this is the enterprise-lane thesis. Pricing $28–$35/seat/mo, 20–50 seats per deal.

## Media training and PR

**Audience:** Legal/PR teams prepping execs for hostile interviews, earnings calls, crisis comms.

**Scenario:** Exec is going on CNBC for earnings. Legal and PR have rehearsed the safe messages. They need to drill the hostile questions.

**Talq's role:**

- Moderator persona: "hostile journalist" archetype
- Practice the bridges: "the real point is..."
- Coaching cue on when to acknowledge vs redirect

**This is a specialized sub-case of the enterprise comms lane.**

## Customer advocacy and reference programs (enterprise)

**Audience:** Customer marketing leaders at B2B SaaS companies running reference programs.

**Scenario:** Your best customers speak on reference calls, analyst briefings, launch webinars, and case-study interviews. Today, customer advocacy teams hire media coaches to prep these customers.

**Talq's role:**

- Give reference customers Talq access (org-paid)
- They self-serve prep for upcoming speaking engagements
- Advocacy leader sees aggregate: which customers are ready to speak, who needs more rehearsal

**This is the sleeper enterprise lane.** B2B SaaS reference programs have formal budgets for this, and no existing tool serves the use case directly.

## Not a use case

- **Replacing live meetings.** Talq is deliberate practice, not ambient coaching. Poised and Yoodli serve the live-coaching shape.
- **Full presentations.** If the user is doing a 45-minute keynote, that's a different format. Talq is Q&A-first.
- **Language learning.** BoldVoice and Speeko own accent/pronunciation. We don't go there.
- **Written communication.** Grammarly et al. No overlap.

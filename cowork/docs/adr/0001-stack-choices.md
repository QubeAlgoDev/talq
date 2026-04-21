# ADR 0001: Stack Choices

**Status:** Accepted  
**Date:** 2026-04-20  
**Context:** Choosing the core technology stack for Talq across all platforms.

## Decision

See [ARCHITECTURE.md](../ARCHITECTURE.md) § Stack choices (locked).

- **Backend:** FastAPI (Python 3.11+) + SQLAlchemy 2.0 + Postgres 15+
- **Auth:** Clerk
- **Payments:** Stripe (web/enterprise) + RevenueCat (mobile)
- **AI:** Claude Haiku (default), Gemini Flash (fallback), Whisper (transcription)
- **Storage:** Cloudflare R2
- **Hosting:** Fly.io
- **iOS/macOS:** Swift + SwiftUI (multiplatform)
- **Windows:** Tauri
- **Web admin:** Next.js 14+

## Rationale

Documented in ARCHITECTURE.md. Key drivers:
- Python unifies backend + analysis code
- Clerk buys auth instead of building it
- RevenueCat normalizes IAP across iOS/Android
- Tauri gives Windows coverage without a C#/WinUI build

## Consequences

Any change to this stack requires a new ADR before implementation.

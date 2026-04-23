# Talq iOS / macOS

Swift + SwiftUI multiplatform app. iOS 16+, macOS 13+.

## Project layout

```
TalqApp.swift          — @main entry, platform selection
App/                   — Shared app shell (MainTabView)
Features/
  Panels/              — Panel list, CRUD, question list
  Recorder/            — Audio recording + take capture
  Dashboard/           — Usage card, recent takes
  Upgrade/             — Pro paywall (StoreKit 2)
  Onboarding/          — Sign in with Apple/Google
Core/
  Networking/          — APIClient (typed, async/await)
  Auth/                — Clerk iOS SDK wrapper
  Audio/               — AVAudioEngine recorder
  Billing/             — StoreKit 2 + RevenueCat
DesignSystem/          — Colors, tokens from design-tokens.json
```

## Key rules

- SwiftUI first, one view per file
- `@Observable` (iOS 17+) preferred, `@StateObject` fallback for iOS 16
- SwiftLint on every PR
- XCTest for logic, XCUITest for critical flows
- StoreKit 2 for purchases, RevenueCat for receipt validation
- Sign in with Apple required (App Store policy)

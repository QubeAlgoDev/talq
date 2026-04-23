# Talq Web — Admin Portal + Marketing

Next.js 14+ App Router with TypeScript strict, Tailwind, shadcn/ui.

## Quick start

```bash
cd web
cp .env.example .env.local
npm install
npm run dev          # http://localhost:3000
```

## Layout

```
app/
  (marketing)/     — Landing, pricing pages
  (app)/           — Logged-in consumer app (browser access tier)
  (admin)/         — Enterprise admin portal (members, BYO keys, analytics)
components/
  DesignSystem/    — Shared components
lib/
  api-client.ts    — Typed API client (generate from OpenAPI)
```

## Key rules

- TypeScript strict mode
- Design tokens imported from `../design-tokens.json` via tailwind.config.ts
- API client generated from backend OpenAPI: `npm run generate-api`
- Auth via @clerk/nextjs

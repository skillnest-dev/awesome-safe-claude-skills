# CLAUDE.md — web app (React / Next.js + TypeScript)
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Written for Next.js App Router + TypeScript; swap the commands if you use Vite, Remix or SvelteKit. -->

## Project
- <What the app does, for whom, in one sentence.>
- Stack: Next.js <version> (App Router), TypeScript strict, <Tailwind / CSS Modules>, <Prisma / Drizzle> on <Postgres>.

## Commands
- Dev server: `pnpm dev` (http://localhost:3000)
- Type check: `pnpm tsc --noEmit`
- Lint: `pnpm lint`
- Unit tests: `pnpm test` · one file: `pnpm test <path>`
- E2E: `pnpm exec playwright test` (the dev server is started by `webServer` in `playwright.config.ts`)
- DB migration: Prisma: `pnpm prisma migrate dev --name <change>` (if it asks to reset the database, stop and ask) · Drizzle: `pnpm drizzle-kit generate` then `pnpm drizzle-kit migrate`. Read the generated SQL before applying.

## Where things live
- `app/`: routes. Server Components by default; add `"use client"` only for state, effects, event handlers or browser APIs, and push it down to the smallest component.
- `components/`: shared UI. One component per file, named export, file name = component name.
- `lib/server/`: server-only helpers (data access, auth); each file starts with `import "server-only"`. `lib/`: code safe for both sides.
- `app/api/**/route.ts` or Server Actions: all writes go through here. Each one validates input with <zod> and checks the user's session and permissions itself.

## How to work here
- Fetch data in Server Components; don't add a client-side fetch for data the server already has.
- Every form input is validated on the server, even if the client validates too.
- After UI changes, check the page at 375px and 1280px widths and make sure there are no console errors.
- Run `pnpm tsc --noEmit && pnpm lint` and `pnpm test <path>` for the files you changed before saying a task is done.

## Code style
- TypeScript strict: no `any`; prefer `unknown` + a type guard.
- Styling: <Tailwind utility classes; no inline style objects>.
- Accessibility: every interactive element is a real `<button>`/`<a>`, images have `alt`, inputs have labels.

## Never
- Never expose server secrets to the client: only `NEXT_PUBLIC_*` variables reach the browser.
- Never disable a lint rule or add `@ts-ignore` to make an error go away; fix the cause or ask.
- Never edit files in `.next/`, `node_modules/` or generated client code.

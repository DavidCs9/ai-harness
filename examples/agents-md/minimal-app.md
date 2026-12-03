# Acme Web App

A single Next.js application backed by Postgres. Deployed on Vercel. Read this
file before changing code; it records what the codebase does not make obvious.

## Commands

| Task | Command |
| --- | --- |
| Install | `pnpm install` |
| Development | `pnpm dev` |
| Test | `pnpm test` |
| Typecheck | `pnpm typecheck` |
| Lint | `pnpm lint` |
| Database migrations | `pnpm db:migrate` |

Run tests and typecheck before claiming a task is done. If a command cannot run
locally, say so instead of assuming it passed.

## Conventions

- Server code lives in `src/server/`; never import it from client components.
- Validate every external input at the boundary with the schema in
  `src/server/schemas/`. Do not add ad-hoc parsing.
- Dates are stored in UTC and formatted only at the edge.
- Money is integer cents. Never use floats for amounts.
- Prefer server components; add `"use client"` only when browser state or an
  effect requires it.

## Structure

```
src/
├── app/          Routes and layouts
├── components/   Shared UI
├── server/       Actions, queries, auth, schemas
└── lib/          Framework-free helpers
```

## Boundaries

- Do not edit `src/server/migrations/` by hand; generate migrations.
- Do not change dependencies without stating the reason and the alternatives.
- Do not commit `.env.local` or any credential.
- Ask before running a migration against a shared database.

## Delegation

Use hub-and-spoke by default. The main agent keeps scope, decisions, integration,
and final verification, and delegates focused research or bounded edits to
subagents with an objective, context, file boundaries, acceptance criteria, and a
reporting format. Workers do not delegate further. Work directly only for
trivial tasks or when delegation is unavailable.

## Verification

`pnpm test` must pass for touched packages. For UI changes, start the app and
confirm the affected screen renders; if you cannot, say which screen is
unverified.

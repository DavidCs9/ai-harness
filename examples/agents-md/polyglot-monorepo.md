# Atlas Monorepo

A pnpm + Turborepo workspace with a TypeScript web app, a Python API, and shared
packages. Read this before running commands or changing cross-package contracts.

## Layout

```
apps/
├── web/            Next.js frontend
└── api/            FastAPI service
packages/
├── ui/             Shared React components
├── contracts/      OpenAPI schema and generated clients
└── config/         Shared lint and TypeScript config
infra/              Terraform and deployment manifests
```

## Commands

Run from the repository root unless noted.

| Task | Command |
| --- | --- |
| Install JS dependencies | `pnpm install` |
| Install Python dependencies | `cd apps/api && uv sync` |
| Run everything | `pnpm dev` |
| Test all JS packages | `pnpm test` |
| Test the API | `cd apps/api && uv run pytest` |
| Typecheck | `pnpm typecheck` |
| Lint | `pnpm lint` |
| Regenerate API clients | `pnpm contracts:generate` |

Turborepo caches by package. When a check looks suspiciously fast, run it for
the affected package directly before trusting the result.

## Cross-package rules

- `packages/contracts/openapi.yaml` is the source of truth for the HTTP API.
  Change it first, regenerate clients, then update the API and web app.
- `packages/ui` must not import from `apps/`. If a component needs app data,
  pass it through props.
- The Python API must not import JS packages. Duplicate small constants rather
  than creating a cross-language build step.
- Shared TypeScript config changes affect every package; run the full
  typecheck after editing `packages/config`.

## Boundaries

- Do not edit generated files under `packages/contracts/generated/`.
- Do not modify `infra/` without an explicit request; changes there can affect
  production.
- Do not run `terraform apply`. Propose the plan and wait for approval.
- Keep secrets in the deployment environment. `.env.example` documents names
  only.

## Delegation

Use hub-and-spoke by default. The coordinator owns scope, decisions, integration,
and final verification. Delegate focused investigation and bounded edits to
subagents with disjoint scopes, a clear brief, and a compact reporting format.
Workers do not delegate further; they return evidence and blockers. Work directly
only for trivial tasks or when delegation is unavailable.

## Verification

Before reporting completion:

1. Run the tests for every package you touched.
2. Run typecheck if you changed TypeScript.
3. If you changed the API contract, confirm both generated clients are current.
4. Report the exact commands and results, including pre-existing failures.

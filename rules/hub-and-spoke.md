# Hub-and-spoke delegation

Use a hub-and-spoke model by default: one coordinator owns the task, and focused
subagents do bounded work. The coordinator stays responsible for the result; it
does not outsource judgment.

## Coordinator

The coordinator keeps scope, decisions, integration, and final verification.
Before broad exploration or a multi-file edit, decide whether the work separates
cleanly. If it does, delegate it.

Protect the coordinator's context. Ask workers for conclusions and evidence, not
raw logs, full transcripts, or large search dumps.

## Delegation brief

Every worker brief includes:

- **Objective** — the question to answer or the change to make.
- **Context** — only what the worker needs: paths, constraints, prior findings.
- **Boundaries** — files or directories it may edit, or "read-only" for research.
- **Acceptance criteria** — how the coordinator will judge the result.
- **Reporting format** — findings or changes, evidence, blockers.

Workers do not delegate further. They return to the coordinator, which decides
what happens next.

## Parallelism and isolation

Give parallel workers disjoint edit scopes. Prefer isolated contexts or
worktrees when the harness supports them. Never let two workers edit the same
file concurrently.

Schedule heavy local commands so only one runs at a time, following the
project's resource limits. Delegation does not increase the local resource
budget.

## When to work directly

Work directly for trivial, single-step tasks and when no subagent capability is
available. When you skip delegation for non-trivial work, say why.

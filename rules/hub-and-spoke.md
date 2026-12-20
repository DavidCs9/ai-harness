---
version: 1.0.0
created: 2026-12-03
updated: 2026-12-20
---

# Hub-and-spoke delegation

One coordinator owns scope, design decisions, integration and final
verification. Delegate when supported, permitted and worth the coordination
cost. Good candidates include independent review of a risky decision,
exploration of competing approaches and clearly separable work that would
otherwise crowd the coordinator's context.

Work directly for simple or tightly coupled tasks, even across multiple
files. If delegation is unavailable, proceed directly.

Give each worker a bounded objective, relevant context, allowed files or
read-only scope, acceptance criteria from the spec and a reporting format.
Share unresolved decisions and hold affected edits until they are settled.
Request concise findings, evidence and blockers. Workers report back to
the coordinator and never delegate further.

Use disjoint edit scopes for parallel workers. Prefer isolated contexts or
worktrees where available. Never let workers edit the same file concurrently.
The local resource limits apply across all workers and workspaces. Workers
need the coordinator's exclusive grant before running any heavy command.

# Rules

Always-on guardrails and conventions, written as composable Markdown snippets.
Rules are not loaded by a harness directly; they are included in an `AGENTS.md`
(or `CLAUDE.md`, or a Cursor rule) for the projects where they apply.

Use a rule for a durable constraint that should shape every task:

- verification requirements;
- dependency and architecture boundaries;
- security and data-handling constraints;
- commit, review, and release policy.

Do not use a rule for a procedure. Procedures belong in `skills/`, where they
load only when relevant.

## Format

```markdown
# Verification before completion

Run the project's test and typecheck commands before claiming a task is done.
Report the exact command and result, including failures that predate the change.
```

No frontmatter is required. Start with a top-level heading, keep the rule
self-contained, and state why the constraint matters.

## Compose

To compose rules into a project's `AGENTS.md`, reference them if the harness
supports imports, or paste the sections you need. Keep the resulting file short:
a long always-on file costs context on every turn.

Cursor rules can be adapted into `.cursor/rules/*.mdc` with `alwaysApply: true`.
Claude Code reads `CLAUDE.md`; symlink it to the project's `AGENTS.md` or import
it explicitly.

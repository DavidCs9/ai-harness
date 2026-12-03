---
name: {{NAME}}
description: {{DESCRIPTION}}
---

# {{TITLE}}

## When to use

Describe the concrete situations this skill covers. The description above is
what a harness sees before loading the skill; this section can add nuance for
the model once it has decided to read the file.

## Workflow

1. State the first action.
2. State the next action and why it matters.
3. Stop and ask before any irreversible or externally visible step.

## References

Read only what the current task needs:

- `references/` — detailed documentation, schemas, or examples.
- `scripts/` — deterministic helpers. Run them instead of reimplementing the logic.

## Output

Describe the expected shape of the result. Use an exact template when the
output must be stable across invocations.

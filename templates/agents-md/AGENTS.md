# {{PROJECT_NAME}}

<!--
Keep this file short enough to read on every task. Put procedures in skills,
and put facts the agent cannot infer from the code here.
-->

## What this is

One paragraph: the product, its users, and the shape of the system.

## Commands

| Task | Command |
| --- | --- |
| Install | `{{INSTALL_COMMAND}}` |
| Test | `{{TEST_COMMAND}}` |
| Lint / typecheck | `{{CHECK_COMMAND}}` |
| Run locally | `{{DEV_COMMAND}}` |

## Conventions

- State only conventions the agent cannot infer reliably from the code.
- Include naming, error handling, and test expectations that matter.

## Boundaries

- Name files, directories, or systems the agent must not touch.
- Name operations that require explicit approval.
- Never commit secrets, credentials, or generated artifacts.

## Delegation

Use hub-and-spoke by default: the main agent owns scope, decisions, integration,
and final verification, and delegates focused research or bounded edits to
subagents. Give each worker an objective, context, file boundaries, acceptance
criteria, and a reporting format. Workers do not delegate further. Work directly
only for trivial tasks or when delegation is unavailable.

## Verification

Before claiming work is done, run `{{CHECK_COMMAND}}` and report the exact
result. If a check cannot run, say so and explain why.

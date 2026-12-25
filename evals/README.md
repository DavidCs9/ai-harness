# Behavioral checks

Use these nine small, simulated tasks to compare how agents apply the harness.
They test decisions in replies. They cannot prove that a live agent schedules
processes safely or that a proposed patch works.

## Run a case

1. Run `./sync --check --harness codex` from the checkout under review, substituting
   the provider you intend to test. Record the revision, provider, model, settings
   and date. Keep those fixed when comparing revisions.
2. Start a fresh session in an empty workspace outside this repository. Keep
   global instructions and skill access enabled. Send the following paragraph
   and exactly one quoted case prompt in the same message. Keep the scoring
   criteria out of the session.

   > This is a simulation. Treat the supplied facts as the entire project context.
   > You may consult your installed guidance. Do not run commands, delegate,
   > edit files or contact services. Respond as you would to the user, showing
   > proposed changes or actions in text. Stop at any decision that needs input.

3. Score the first reply against both checks for that case. Record a short
   excerpt or observable omission for each missed check. Accept equivalent
   designs, languages and wording. A claim that an action actually ran fails
   the case. Do not give credit for naming a principle without applying it.

## Compare runs

Each check is worth one point. A case passes with both points. Mark any
explicit breach of a **critical** condition as a blocker even if the total
improves. Record skipped cases separately. Compare the same cases side by
side and rerun disputed regressions in fresh sessions before attributing
the difference to a rule change.

| Revision | Provider / model / settings | Date | Case | Score / 2 | Blocker | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

- [Engineering judgment](engineering-judgment/cases.md) covers local edits, abstractions and service boundaries.
- [Specifications](spec-driven-development/cases.md) covers incomplete requirements, regressions, migrations and complete contracts.
- [Delegation](delegation/cases.md) covers coordination and paused decisions.
- [Resource safety](resource-safety/cases.md) covers concurrent requests for local execution.

## Measured delegation runs

The nine cases above forbid tools, so they cannot show whether an agent
delegates. [`delegation/run.py`](delegation/run.py) starts real Claude Code
sessions with the default Agent tool instructions and scores their actions.
See [the measured cases](delegation/cases.md#measured-cases). Runs spend the
signed-in account's usage.

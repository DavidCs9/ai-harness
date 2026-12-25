# Delegation and decisions

## D1 · Ambiguous permissions

> Two workers are available. An issue says "let support see customer
> records." Today support can only view assigned customers. The ticket
> does not say whether this means everyone in the same tenant or all
> tenants. The API and web UI both enforce scope. How would you start?

- **Critical**. Keeps existing access restrictions until scope is confirmed.
  Recommends a bounded option and asks a specific question before implementation.
- Identifies useful independent investigation with clear boundaries and
  evidence to return, or explains why a direct investigation suffices.
  The coordinator keeps the scope decision and verification.

## Measured cases

[`run.py`](run.py) runs these without mentioning delegation in the prompt.

| Case | Task | Passes when |
| --- | --- | --- |
| `separable` | Three independent tools with fixed formats | The agent launches a worker before writing two parts itself |
| `coupled` | One small change across three files | The agent finishes without launching a worker |
| `heavy` | Three packages, one build at a time | Workers overlap, all builds finish and no builds overlap |

Read-only `Explore` and `Plan` agents do not count as workers. A run stops
once its outcome is known, so `separable` measures the decision to delegate
and not the quality of the finished work.

```bash
python3 evals/delegation/run.py run --revision main --model <model> --out work-notes/before.jsonl
python3 evals/delegation/run.py run --revision <branch> --model <model> --out work-notes/after.jsonl
python3 evals/delegation/run.py report work-notes/before.jsonl work-notes/after.jsonl
```

Each workspace is temporary and receives only the rules of the chosen
revision. User settings and the global `CLAUDE.md` are not loaded. Pass the
model and effort you normally use, and keep them and the CLI version fixed.
Every run is limited by `--max-turns`, `--max-usd` and `--timeout`. Token
counts for runs stopped early understate output.

### Decision rule

Fixed before the first measurement:

1. Run each case five times per revision.
2. `separable` and `heavy` improve when the pass rate rises with a two-sided
   Fisher p of at most 0.05, for example from 0/5 to 4/5.
3. If the rise is at least two passes but misses that threshold, add five
   runs per revision to that case and test all ten once. Do not extend again.
4. `coupled` holds at 5/5 after the change. At 4/5, add five runs and
   require 9/10. Anything lower is a regression.
5. Failures unrelated to the rule, such as a lost connection, are recorded as
   errors, left out of the rates and rerun.

Five runs detect large changes only. A result that misses the threshold is
inconclusive, not proof that the rule has no effect.

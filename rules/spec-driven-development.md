---
version: 1.1.0
created: 2026-12-20
updated: 2026-12-23
---

# Spec-driven development and property-based testing

Look for the intended behavior in the request, docs and tests. Reuse a
sufficient spec and proceed. Treat existing tests as evidence of the
contract. Investigate discrepancies before changing expectations. Never
weaken a test merely to make an implementation pass.

When a spec is missing or incomplete, weigh uncertainty, impact and
reversibility. A one-line permissions change may warrant more care than
a mechanical refactor across several components.

- For a small, clear change, an example or regression test can suffice.
- If important behavior or risk remains unclear, proactively propose a
  short spec before coding. Explain the gap and include a first draft
  in the conversation. Follow project conventions for durable specs.
- If an open decision materially affects users, compatibility or the cost
  of undoing the change, recommend an option and ask before implementing
  the affected part. Continue independent work. Otherwise state assumptions
  and proceed without requiring approval of the spec.

When the work is AI-driven, meaning you write both the spec and the code,
nobody else has checked the spec, and its mistakes carry into the tests and
the code. If the change affects business rules or money, follow this order,
even for a small fix:

1. Write or correct the spec.
2. Audit it for contradictions, gaps, undefined cases and conflicts with
   existing rules. Revise and audit again until nothing material remains.
   Do not write code before then.
3. Write the property tests, or examples where no general rule holds.
4. Change the code last.

Skip this loop when the user directs the implementation or supplies the spec.

Keep the spec proportional. Cover the intended outcome, scope, observable
acceptance examples, invariants and relevant failure cases. Identify open
decisions and how to verify the result.

Use examples to pin down specific results. When a rule holds across many
inputs or sequences of actions, prefer a property-based test. Derive the
property from the contract so the test can catch mistakes in the algorithm.
For example, sorting must produce ordered output and preserve the count of
each value, including duplicates.

Favor existing tools. Generate varied inputs within the stated domain,
including boundary cases. Check invalid inputs separately when their behavior
is defined. A small exhaustive table may suffice for a finite domain.

When practical, see the check fail for the expected reason before implementing
the change. Shrink failures to a minimal counterexample and keep it as a
regression case. Record a seed or replay instructions when useful. Verify against
the spec. Report the checks run, their results and what remains unverified.

# Spec-driven development and property-based testing

Look for an existing spec in the request, docs and tests. Reuse or update
it where possible. If it is missing or incomplete, judge the need for a
written spec by uncertainty, impact and reversibility. Even a one-line
change to permissions can warrant a spec.

- For a small, clear, reversible change, state the expected behavior in
  an example or regression test and proceed.
- For changes spanning components, affecting public contracts or persisted
  data, or involving significant ambiguity, proactively propose a short
  spec before coding. Explain what it would clarify and include a first
  draft in the conversation. Follow project conventions for durable specs.
- If an open decision materially affects users, compatibility or the cost
  of undoing the change, recommend an option and ask before implementing
  the affected part. Otherwise state assumptions and proceed without
  requiring approval of the spec.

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
regression case. Record a seed or replay instructions when useful. Verify the
result against the spec and flag any behavior left unchecked.

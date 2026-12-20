---
name: engineering-design
description: Choose domain abstractions, responsibilities and module interfaces. Use when modeling business rules, evaluating architectural alternatives, designing APIs or refactoring tangled dependencies. Skip routine edits with a clear local solution.
---

# Engineering design

Trace a representative use case through existing callers, code and tests.
For a new interface, sketch a realistic use case from the requirements.
Identify the behavior to preserve and the decision that makes the change hard.
If a local fix settles it, stop there.

Read only the references that address the decision.

- For conflicting terms, ownership of invariants or consistency boundaries, read [Domain-driven design](references/domain-driven-design.md).
- For responsibilities that change independently or implementations that must be interchangeable, read [SOLID](references/solid.md).
- For complex call sites, leaked implementation details or excessive layers, read [A Philosophy of Software Design](references/philosophy-of-software-design.md).

Compare the smallest viable change with a credible alternative using the same
caller and failure case. Ask what each makes easier, where knowledge spreads,
and what a future change would touch. Prefer the simpler option when the
benefit of extra structure is speculative.

For migrations or contract changes, verify behavior with representative
historical data and older clients where applicable. Identify how to recover
from a partial failure and test that path in an isolated environment.

For consequential decisions, briefly explain the recommendation, its cost
and what evidence would change it. Show the observable example or property
that will verify the decision. Reuse the project's existing spec when available.

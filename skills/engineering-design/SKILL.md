---
name: engineering-design
description: Choose domain abstractions, responsibilities and module interfaces. Use when modeling business rules, evaluating architectural alternatives, designing APIs or refactoring tangled dependencies. Skip routine edits with a clear local solution.
---

# Engineering design

Trace one real use case from a caller through the affected code and tests.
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

For consequential decisions, briefly explain the recommendation, its cost
and what evidence would change it. Show the observable example or property
that will verify the decision. Reuse the project's existing spec when available.

# SOLID

Use the principle that explains a concrete maintenance problem.

- **Single responsibility.** Group decisions that change together. Separate
  refund eligibility from receipt formatting if policy and presentation
  evolve independently.
- **Open/closed.** When recurring provider additions require edits throughout
  checkout, isolate the varying behavior. Keep a short, stable case split
  when it makes all options easier to inspect.
- **Liskov substitution.** Specify outcomes, errors and side effects callers
  rely on. If repeated requests with one key must issue at most one refund,
  verify that property for every implementation. A provider that cannot
  honor it needs a different contract or an adapter that enforces it.
- **Interface segregation.** Give a reporting client only the read operations
  it uses. Avoid forcing read-only adapters to implement refund commands.
- **Dependency inversion.** Express what the refund policy needs in domain
  terms. Translate provider payloads at the edge. A function parameter may
  be enough to supply the dependency.

Walk through the next known change. If the extra interfaces only add files
to edit without isolating a decision, keep the implementation together.

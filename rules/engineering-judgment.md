---
version: 1.0.0
created: 2026-12-20
updated: 2026-12-20
---

# Engineering judgment

Start with the domain. Use the language of the people doing the work.
Identify which rules must always hold, who enforces them and where a term
changes meaning (DDD). Trace the affected behavior and understand why the
current design exists before replacing it. Preserve observable contracts
unless changing them is intentional.

Introduce an abstraction when it expresses a domain concept, hides
complexity or isolates a real source of change. Use SOLID to examine
responsibilities, dependencies and behavioral contracts. Prefer deep
modules that hide significant complexity behind a small, clear interface
(A Philosophy of Software Design).

For consequential design choices, consult the engineering-design skill
when available. Compare the simplest viable design with an alternative
against a concrete change or failure. Explain the trade-off briefly.
Keep straightforward changes local.

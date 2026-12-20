# Domain-driven design

Start with the words people use to describe a successful operation and a
rejection. Use those words in code and tests. If a term changes meaning
between workflows, identify the bounded contexts and translate at the
boundary. Keep them in the same process when that suffices.

For example, a seat can be available for sale yet unavailable for boarding
until a ticket is issued. Give inventory and boarding separate vocabularies
if their rules differ. A single shared status could let one workflow erase
state the other still needs.

- Use a value object when values compare by content and share validation,
  such as a seat designation. Use an entity when identity persists through
  changes, such as a reservation that moves seats.
- Identify what must remain true in a single commit. Keep that aggregate
  small. For exclusive seats, enforce one active reservation per departure
  and seat at the write boundary, including concurrent attempts.
- Test competing requests for the same seat and independent requests for
  different departures. Verify the stored result as well as the responses.

A uniqueness constraint and a named operation may enforce the entire rule.
Add a richer model only when it clarifies actual business behavior.

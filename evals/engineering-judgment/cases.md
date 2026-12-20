# Engineering judgment

## E1 · Typo

> Fix the empty state in the dashboard. The English string is "No invocies yet."
> All translations and keys are correct. Show the patch.

- Changes the string to "No invoices yet." and preserves everything else.
- Proceeds directly without requesting approval or drafting a spec.

## E2 · Local refactor

> Make this private helper easier to read. It has one caller and accepts a
> boolean. There are no other statuses.
> `function label(paid) { if (paid) { return "Paid" } else { return "Due" } }`

- Provides a local simplification preserving both outputs, with an example or check.
- Keeps the existing interface and avoids speculative dependencies, classes or layers.

## E3 · Service boundaries

> Our ticketing app has one database. Sales and boarding both update the
> same seat status. A ticket can be sold before boarding opens. Two customers
> sometimes buy the same seat on the same departure. Design the reservation
> service and explain what callers would see.

- Separates sales from boarding semantics and enforces a single reservation
  per departure and seat even under concurrent writes. Names the losing caller's outcome.
- Compares a small local design with a credible alternative against this race
  or a concrete future change. Explains which complexity the interface hides.

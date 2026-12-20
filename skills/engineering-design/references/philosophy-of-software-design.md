# A Philosophy of Software Design

Inspect representative callers or sketch a realistic use case for a new
interface. List the ordering rules, flags, failure
handling and internal details each must understand. Repeated knowledge is
a candidate for information hiding.

For example, if every caller loads a seat, checks availability, acquires a
lock and saves a reservation, consider a single operation such as
`reserve(departure, seat, passenger)`. Put the availability check and write
inside one atomic operation. Expose outcomes the caller can act on, such as
a seat conflict. Keep the decision to offer another seat with the caller.

Evaluate depth by how much complexity the interface hides. A small wrapper
that repeats every underlying option and error may add a layer without
reducing the caller's work. A broad operation that silently chooses policy
can make behavior harder to predict.

Compare two interface sketches against success, failure and a plausible
change in storage. Prefer the one that localizes the change while keeping
meaningful choices visible. Document guarantees that the signature cannot
express, then verify them through the public interface.

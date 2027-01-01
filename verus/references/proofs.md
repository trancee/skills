# Repair Verus proofs without changing the claim

Run with `--expand-errors` and fix the first failure. Separate unsupported Rust from an unproved condition before adding proof code.

- **Mutable references.** On the current baseline, a precondition uses `*x` for `x: &mut T`, and a postcondition relates `*old(x)` to `*final(x)`. Older toolchains differ; see the [mutable-reference guide](https://verus-lang.github.io/verus/guide/mutable-references.html).
- **Loops.** A loop body knows only its invariant. State bounds, unchanged state and the link to the pre-loop value there. With `break`, use `invariant_except_break` and a loop `ensures`.
- **Recursion.** Call the lemma recursively as the induction hypothesis. Raising the unfolding fuel does not replace that.
- **Collections.** Reason over `v@`, state that other indices are unchanged, and compare with extensional equality (`=~=`).
- **Quantifiers.** The trigger must mention every quantified variable and must match a term already present. Prove points with `assert forall ... by`. Avoid a broad `broadcast` and triggers that feed themselves. Prove a witness exists before using `choose`.
- **Arithmetic.** Prove machine bounds separately from mathematical equalities. [Nonlinear](https://verus-lang.github.io/verus/guide/nonlinear.html) and [bit-vector](https://verus-lang.github.io/verus/guide/bitvec.html) queries run in isolation, so pass in every fact they need.
- **Solver limits.** [Profile](https://verus-lang.github.io/verus/guide/profiling.html), split the query and narrow triggers before raising `rlimit`.
- **Unsafe code and concurrency.** Use the permission tokens and invariants in `vstd`. Contracts on external code are trusted, so audit them against the [trusted computing base](https://verus-lang.github.io/verus/guide/tcb.html).

After the repair, run the full check again. For a new proof setup, also confirm that a deliberately wrong but reachable claim fails for the expected reason.

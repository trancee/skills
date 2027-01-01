# Diagnostics and exploration

Source: [Miri flags at 7ebe0ef](https://github.com/rust-lang/miri/blob/7ebe0efe1f45c251dce47bb0abbe183a356df886/README.md#miri--z-flags-and-environment-variables). Flags follow the installed nightly.

## Trace a report

```bash
MIRIFLAGS="-Zmiri-seed=0 -Zmiri-backtrace=full" cargo +nightly-2026-11-17 miri test test_filter
```

- `-Zmiri-track-alloc-id=123` traces an allocation from the report; add `-Zmiri-track-alloc-accesses` for reads and writes. IDs change when the code or configuration changes.
- `-Zmiri-track-pointer-tag=456` shows where a pointer tag was created and invalidated. Fix the invalidating operation, not the later access.
- `-Zmiri-track-weak-memory-loads` shows atomic loads that return an older value.
- Interpreted code does not see the host environment. For panic backtraces, use `-Zmiri-env-set=RUST_BACKTRACE=1`.

## Repair notes

- An integer round trip does not repair provenance or ownership.
- `UnsafeCell` permits interior mutation, not other aliasing violations.
- `volatile` is not synchronization.
- For packed or unaligned data, use the unaligned raw operations **without** first creating a reference.
- Padding bytes are uninitialized. Do not read them as data.

## Explore more executions

```bash
MIRIFLAGS="-Zmiri-many-seeds=0..4" cargo +nightly-2026-11-17 miri test test_filter
MIRIFLAGS="-Zmiri-seed=2" cargo +nightly-2026-11-17 miri test test_filter
MIRIFLAGS="-Zmiri-tree-borrows" cargo +nightly-2026-11-17 miri test test_filter
RUSTFLAGS="-Zrandomize-layout" cargo +nightly-2026-11-17 miri test test_filter
```

- The seed range is half-open: `0..4` runs seeds 0 to 3, in parallel.
- A seed reproduces a run only with the same input, features, target, nightly and flags. Disabled isolation breaks this.
- Stacked Borrows is the default; Tree Borrows is an experimental alternative. A pass under one does not cancel a report under the other, and Rust has not settled the final rules.
- `-Zmiri-strict-provenance` is stricter than the language. A rejection of an integer-to-pointer cast is not always UB.
- Set `RUSTDOCFLAGS` as well if doctests need layout randomization.
- Weak-memory emulation is incomplete. For subtle atomic algorithms, also use a model checker such as Loom.

## Unsupported operations and host access

- Code can silently take a fallback when a system function is missing. In a separate run, `-Zmiri-error-on-unknown-optional-symbols` reports unknown weak symbols, `dlsym` lookups and syscalls. It exists in [nightly-2026-12-18](https://github.com/rust-lang/rust/blob/78147363537551730187a46a130ed2bc2b08a8bd/src/tools/miri/README.md) but may be missing in older ones.
- Pass single variables with `-Zmiri-env-forward=NAME` or `-Zmiri-env-set=NAME=value`.
- `-Zmiri-disable-isolation` gives access to the host clock, random numbers and files. Use it only for reviewed code. It does not add FFI or network support.
- `-Zmiri-native-lib` is experimental. It does not check the C code and loses track of initialization and provenance in shared memory.
- `-Zmiri-ignore-leaks` also changes how threads that are still running at exit are treated. Keep the leak check in the normal run.

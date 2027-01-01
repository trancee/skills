---
name: miri
description: "Runs Miri for Rust UB. Use for provenance, aliasing, uninitialized or misaligned memory, races, weak memory, cross-target tests, and CI. Don't use for soundness proofs or native benchmarks."
compatibility: "Requires rustup and a nightly providing miri/rust-src; smoke helper requires Python 3.9+."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "runtime-safety"
  source: "https://plf.inf.ethz.ch/research/popl26-miri.html"
  sourceVersion: "nightly-2026-11-17 rust/miri-preview@5df8c02afdf6b882bc301442cea70f026e3d3974 (Linux x86-64 smoke baseline); nightly-2026-12-18 rust/miri-preview@78147363537551730187a46a130ed2bc2b08a8bd (manifest and diagnostic flag inspected); POPL26 DOI 10.1145/3776690"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-23T16:47:57+00:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:08:12+01:00"
---

# Miri: dynamic undefined-behavior detection for Rust

## Purpose

Run Rust tests under Miri to find undefined behavior (UB), classify its diagnostics, and set up reproducible cross-target and CI runs. Use native benchmarks for performance and Clippy for linting.

## Prerequisites

- rustup and a nightly that has `miri` and `rust-src` for the host. Keep the production toolchain unchanged and select the nightly with `+nightly-DATE`.
- Review build scripts and proc macros before you run them. Miri isolates only interpreted code. It is not a security sandbox, and its random numbers must not be used for real keys.

## Limitations

A clean run covers only the executed tests, inputs, schedules, model and target. It does not prove soundness. Flags and aliasing models are experimental and follow the nightly. Read [what a run shows](references/research-scope.md) before you repeat claims from the POPL 2026 paper.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Run when | Command from the skill root |
| --- | --- | --- |
| `scripts/smoke.py` | Check a newly set up nightly or interpreted target without touching consumer code. | `python3 scripts/smoke.py --toolchain nightly-2026-11-17` (see `--help` for `--target`, `--cargo` and `--timeout`). |

Require three passing tests, a dangling-pointer UB diagnostic for the use-after-free control, and a separate memory-leak rejection. The helper uses a disposable package, clears interpreter/compiler overrides, and rejects setup or compiler failures as evidence. These controls test Miri, not the consumer code.

Expect three passing tests, one dangling-pointer UB report and one memory-leak report. The script uses a disposable package and clears flag overrides. It tests Miri, not your code.

## Run

Use a fixed date so that results can be reproduced:

```bash
rustup toolchain install nightly-2026-11-17 --profile minimal --component miri,rust-src
cargo +nightly-2026-11-17 miri setup
cargo +nightly-2026-11-17 miri test --locked -p package-name --lib tests::case -- --exact
```

Check the number of executed tests; a filter without a match also passes. Read [setup, targets and CI](references/setup-targets-ci.md) for selectors, cross-interpretation, missing components and CI.

## Classify the result

| Output | Meaning |
| --- | --- |
| `Undefined Behavior` | Invalid operation under the current model; fix the code |
| `memory leaked` | Miri's leak policy; a leak alone is not UB |
| `unsupported operation` | Miri cannot run this; it proves neither UB nor correctness |
| Panic | An ordinary test failure |
| Isolation error, build error, timeout | No result for this test |

Miri stops at the first UB or unsupported operation, so later tests did not run. Passing natively does not disprove a Miri report.

Read [diagnostics](references/diagnostics-exploration.md) for tracing allocations and pointer tags, seeds, aliasing models and host access.

## Fix

Reproduce the single test, then repair the broken invariant (lifetime, initialization, aliasing or synchronization) in production code. Run it again with the same nightly, seed, target and flags. Turning off a check, or using `cfg(miri)` to skip the unsafe path, is not a fix.

Then widen the search, one configuration at a time:

```bash
MIRIFLAGS="-Zmiri-many-seeds=0..4" cargo +nightly-2026-11-17 miri test test_filter
MIRIFLAGS="-Zmiri-tree-borrows" cargo +nightly-2026-11-17 miri test test_filter
cargo +nightly-2026-11-17 miri test --target s390x-unknown-linux-gnu
```

Keep the regression test for both Miri and native runs. Ignore a test under Miri only if Miri cannot support it, state the reason, and keep it in the native run.

## Troubleshooting

- `cargo miri` not found: install the rustup component. `cargo install miri` is the wrong package, and a distribution's Cargo does not support `+nightly`.
- The nightly has no Miri: pick another date from the [component history](https://rust-lang.github.io/rustup-components-history/).
- `std` or sysroot mismatch: unset `MIRI_SYSROOT` and `MIRI_LIB_SRC`, run `cargo +nightly-DATE miri clean`, then setup again.
- Unsupported FFI or system call: replace only that boundary with an in-memory version. `-Zmiri-disable-isolation` does not add missing functions.

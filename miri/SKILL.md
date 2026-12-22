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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Miri: dynamic undefined-behavior detection for Rust

## Purpose

Use Miri to detect undefined behavior (UB) in a selected Rust execution, diagnose model or unsupported-operation failures, and build reproducible cross-target and CI lanes. Distinguish UB from experimental aliasing/provenance policy and leak checking. Use native benchmarks for performance and Clippy for linting.

## Prerequisites

- Use rustup proxies on `PATH` and select a nightly providing `miri` and `rust-src` for the host. Setup builds the interpreter sysroot and may download dependencies. Follow [upstream Miri documentation](https://github.com/rust-lang/miri/) for the installed nightly; flags and aliasing models are experimental.
- Review Cargo build scripts, proc macros and dependencies before executing them. Miri's default isolation emulates host APIs for interpreted code; it neither confines Cargo's build-time code nor acts as a security sandbox. Keep real secrets and cryptographic key generation out of interpreted tests.
- Run Cargo commands from the consumer's workspace. Resolve bundled resources from the activated skill root and use Python 3.9+ for the smoke helper.

## Limitations

A clean run covers only the executed tests, inputs, schedules, model and target; it does not prove library soundness, exhaustive schedules, or future-compiler compatibility. OS shims and FFI support vary; retain native coverage for unsupported boundaries and arbitrary C/C++ code. Read `references/research-scope.md` when interpreting the POPL26 artifact or a research coverage claim.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Run when | Command from the skill root |
| --- | --- | --- |
| `scripts/smoke.py` | Check a newly set up nightly or interpreted target without touching consumer code. | `python3 scripts/smoke.py --toolchain nightly-2026-11-17` (see `--help` for `--target`, `--cargo` and `--timeout`). |

Require three passing tests, a dangling-pointer UB diagnostic for the use-after-free control, and a separate memory-leak rejection. The helper uses a disposable package, clears interpreter/compiler overrides, and rejects setup or compiler failures as evidence. These controls test Miri, not the consumer code.

## Step 1: Define the checked execution

Identify the package, public API/unsafe contract, tests or binary, features, target, inputs and concurrency behavior. Read repository instructions, toolchain files, Cargo manifests/lockfile/configuration and existing Miri CI before changing them.

Gate: name the execution that will exercise the unsafe contract, the tool/model assumptions, and the trusted build-time code.

## Step 2: Establish a reproducible nightly

1. Read `references/setup-targets-ci.md` for rustup installation, component availability, package/target selection, cross-interpretation and CI. Preserve the production/MSRV toolchain; use an explicitly selected Miri nightly rather than a global override.
2. Run `cargo +nightly-2026-11-17 miri setup` and record `rustc -Vv`, Cargo and Miri versions with the same selector. Substitute the consumer's compatible pin consistently; the shown date is the exercised Linux x86-64 baseline.

Gate: the selected component builds its interpreter sysroot and executes a real test (or the smoke controls for setup-only work). Setup failure is not a program verdict.

## Step 3: Run the consumer path without weakening checks

1. Start with one existing test that exercises the contract, then run the relevant package/feature lanes. Substitute the package and full test path:
   ```bash
   cargo +nightly-2026-11-17 miri test --locked -p package-name --lib tests::case -- --exact
   ```
   Check executed/ignored counts; a zero-match filter does not validate the path. For integration tests or binaries, use the selectors in the setup reference and assert the behavior under the intended inputs.
2. Retain existing meaningful assertions and exercise safe API callers capable of exposing the unsafe implementation's boundary, ownership, initialization, drop or concurrency errors. Native tests and Clippy complement but do not replace interpretation.
3. Capture the first failure, exit code, full diagnostics, features, seed and target before editing. Classify it using `references/diagnostics-exploration.md`; unsupported APIs, isolation denial, build failures and timeouts do not establish UB or acceptance.
4. Limit Miri-specific exclusions to genuinely unsupported boundaries, explain each exclusion, and preserve separate native/integration coverage. Never bypass a known unsafe path merely to obtain a passing Miri lane.

Gate: the intended tests actually execute with checks enabled; every failed or excluded path has an accurate classification.

## Step 4: Diagnose, repair and broaden evidence

1. Read `references/diagnostics-exploration.md` for tracing allocations/pointer tags, provenance, aliasing, races, leak policy, host access and seeded exploration.
2. Minimize the same counterexample and repair the production invariant at its source. Keep input, target, features, nightly, model and flags fixed for failing-before/passing-after evidence. A flag disabling the detector is not a repair.
3. Expand relevant coverage deliberately: bounded `-Zmiri-many-seeds=0..4`, a reproduced single seed, big-endian `s390x-unknown-linux-gnu`, alternative experimental aliasing model, strict-provenance policy or layout randomization. Record each configuration separately and retain the original failure when comparing models.
4. Keep a consumer regression protecting the repaired contract; run it under Miri and natively, followed by the relevant wider suite. Restore normal checks and remove temporary tracing/scaffolds.

Gate: the original invalid execution is fixed under unchanged checking, and remaining inputs/schedules/platform/FFI gaps are explicit.

## Step 5: Integrate and report

1. Follow the setup reference's CI branch for an explicitly pinned nightly, separate setup/test steps, consumer package/feature selectors, cache identity and documented exclusions. Use optional Nextest only with its process-boundary/doctest limitations understood.
2. Copy `assets/run-report.md`; fill exact versions, configuration, commands, executed/ignored tests, exit codes, diagnostics, fix evidence and untested boundaries. Distinguish a leak-policy rejection or unsupported operation from a UB counterexample.

## Troubleshooting

- Missing `cargo miri` -> check rustup proxy PATH and selected nightly's installed components; install the component, not a similarly named Cargo package.
- Missing Miri for a nightly -> consult host component history; deliberately choose and record a compatible date instead of changing production pins.
- Incompatible `std`/sysroot -> inspect compiler/environment overrides, use the selected toolchain's `cargo miri clean`, then repeat setup.
- Unsupported API/FFI/intrinsic -> isolate the boundary, use an equivalent supported path only when it preserves the unsafe contract, and report lost coverage; disabling isolation does not implement missing APIs.
- Panic, leak, aliasing/model disagreement, timeout or race -> follow the diagnostic reference; preserve the original transcript and default checks rather than suppressing the failure.

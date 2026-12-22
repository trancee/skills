---
name: verus
description: "Verifies Rust with Verus. Use for setup, contracts, proof modes, invariants, quantifiers, Cargo proofs, or choosing Vermilion vs Charon/Aeneas. Don't use for Rust tests, Miri, or Lean-only proofs."
compatibility: "Verus release assets require the matching rustup toolchain; baseline Verus 0.2026.12.13.c2ee748 uses Rust 1.100.1. Vermilion requires its own Verus fork and Lean pins; Aeneas requires matching Charon and backend pins."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "theorem-proving"
  source: "https://verus-lang.github.io/verus/guide/"
  sourceVersion: "verus-lang/verus release/0.2026.12.13.c2ee748@c2ee7483d80a0141c54b29955b53c1b4f8774bf6; ilyasergey/vermilion@7c83bbca96940538eb282a67ca923893e5aa0e06; AeneasVerif/aeneas@ab0f2177190919e93e9ad19ede397c239ab229eb"
  createdBy: "github-copilot/gpt-6.2-sol"
  createdAt: "2026-12-18T21:46:08+01:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T18:48:56+01:00"
---

# Verify Rust with Verus

## Purpose

Verify Rust against explicit contracts, repair failed proof obligations without weakening the claim, or select a translated proof model when the task calls for Lean obligations or a functional model.

## Prerequisites

- Preserve the project's verifier, toolchain, crate and feature pins. Inspect CI commands and per-crate opt-in metadata before claiming coverage. For a standalone install, keep the release's `verus`, `cargo-verus`, `vstd` and solver together and install the matching rustup toolchain; follow [setup and Cargo](references/setup.md).
- For translated proofs, use the matching exporter and backend pins in [Vermilion](references/vermilion.md) or [Charon/Aeneas](references/aeneas.md); a stock Verus release does not provide Vermilion's export hook.

## 1. Select the pipeline

1. Rust with source-level contracts, Z3 automation, or supported ownership/concurrency models -> Verus below. Check the pinned [feature reference](https://verus-lang.github.io/verus/guide/features.html) and relevant `vstd` API before promising coverage.
2. Verus syntax + Lean obligations or interactive proofs -> follow [Vermilion](references/vermilion.md) and its source-mapped examples; write proofs in the matching `proofs/` twins.
3. Ordinary safe sequential Rust + a functional model to prove in Lean or another supported prover -> follow [Charon/Aeneas](references/aeneas.md) and its backend tutorial. Keep handwritten proofs and external models separate from regenerated files. These are separate translations, not interchangeable backends for one IR; follow the selected reference's verdict gate.

## 2. Establish the baseline

1. Standalone setup -> use the [half.rs](assets/half.rs) example below. Cargo project -> select the affected crate targets and feature sets using [setup and Cargo](references/setup.md).
2. Identify intended preconditions, inputs and outputs, mutation effects, and proof coverage before editing. Check that callers can satisfy the precondition and that a wrong implementation would violate the postcondition. For conditional postconditions (e.g. `Some` only), specify the other branches when behavior requires them.
3. Keep runtime checks where unverified callers must enforce a precondition. A Verus contract or ghost assertion is not a runtime guard.

## 3. Implement and discharge

1. Use the project's `verus!` or supported opt-in attributes. Separate `exec fn` (runtime), `spec fn` (pure model), and `proof fn`/`proof {}` (erased reasoning). State effects over mathematical values (`int`, `nat`, collection views via `@`); separately prove ranges for executable machine arithmetic, casts, and indexing.
2. For invariants, mutation, termination, quantifiers or solver failures, read [proof repair](references/proofs.md). Start with the first failed obligation; find a concrete counterexample or isolate the missing fact. Use a proved local assertion or lemma, not an assumption or a weakened contract.

## 4. Verify coverage and report trust

1. Rerun the configured verifier over affected opted-in targets, relevant features, and verified dependencies without function/module filters, `--no-verify`, or `cargo verus focus`. Use `--no-cheating` where supported (Cargo root scoping in [setup](references/setup.md)); audit excluded items, `#[verus::trusted]` boundaries, axioms, external specifications/bodies and unverified callers even if it passes. Keep an existing trust policy explicit; never widen it to make verification pass.
2. Require the intended items were checked, zero verification errors, and explicit coverage of dependencies or named exclusions. Run relevant executable tests separately. Report verifier/toolchain, target/features, verified contract, tests and remaining assumptions.

## Examples

Copy [half.rs](assets/half.rs) to a scratch directory and run from there:

```bash
verus --no-cheating half.rs
verus --no-cheating half.rs --compile
./half
```

Require a nonzero verified count and zero errors, plus passing runtime assertions (e.g. `half(9)` returns `4`). On Windows run `half.exe`. Follow the setup reference's deliberately wrong postcondition check in a separate scratch copy to confirm the verifier rejects it.

## Limitations

Verus supports a subset of Rust. Verification applies to the selected code and specifications, not unverified callers, total executable termination, resource exhaustion, or performance unless separately established. A Lean verdict on a translated model checks the emitted statements; report translation fidelity, obligation coverage, and any trusted external models separately.

## Troubleshooting

- Verifier/toolchain mismatch -> check `verus --version` and, for Cargo, `cargo verus --help`; retain the project's pins and use the exact toolchain requested by the distribution.
- Zero verified items or missing crate -> check `[package.metadata.verus]`, `verify = true`, and the selected crate/target/features. A successful ordinary Cargo build is not evidence of verification.
- Unproved obligation -> use `--expand-errors` on the failing item and follow [proof repair](references/proofs.md); distinguish invariants, overflow, and solver limits from unsupported syntax. Rerun the unfiltered coverage check after repair.
- Refused translation or stale obligation hash -> check the selected backend's supported subset and regenerate against the pinned source. Reprove changed statements rather than counting a cached or skipped result.

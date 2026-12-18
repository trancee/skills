---
name: verus
description: "Installs and uses Verus to verify Rust: contracts, executable code, proof modes, loop invariants, quantifiers, Cargo verification, and proof diagnostics. Use also for Verus-to-Lean proofs with Vermilion or when choosing between Verus, Vermilion, and Charon/Aeneas. Don't use for ordinary Rust testing, Miri, or standalone Lean formalization."
compatibility: "Verus release assets require the matching rustup toolchain; baseline Verus 0.2026.12.13.c2ee748 uses Rust 1.100.1. Vermilion requires its own Verus fork and Lean pins; Aeneas requires matching Charon and backend pins."
metadata:
  category: "formal-methods"
  source: "https://verus-lang.github.io/verus/guide/"
  sourceVersion: "verus-lang/verus release/0.2026.12.13.c2ee748@c2ee7483d80a0141c54b29955b53c1b4f8774bf6; ilyasergey/vermilion@7c83bbca96940538eb282a67ca923893e5aa0e06; AeneasVerif/aeneas@ab0f2177190919e93e9ad19ede397c239ab229eb"
  createdBy: "github-copilot/gpt-6.2-sol"
  createdAt: "2026-12-18T21:46:08+01:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-18T21:46:08+01:00"
---

# Verify Rust with Verus

## 1. Select the pipeline

1. Existing project -> retain its verifier, toolchain, crate and feature pins. Inspect CI verification commands and opt-in metadata before claiming coverage.
2. Rust with source-level contracts, Z3 automation, or supported ownership/concurrency models -> Verus below. Verus supports a subset of Rust; check the pinned [feature reference](https://verus-lang.github.io/verus/guide/features.html) and relevant `vstd` API before promising coverage.
3. Verus syntax + Lean obligations or interactive proofs -> [Vermilion](references/vermilion.md). Ordinary safe sequential Rust + a functional model to prove in Lean or another supported prover -> [Charon/Aeneas](references/aeneas.md). These are separate translations, not interchangeable backends for one IR. Follow the selected reference's verdict gate.

## 2. Establish the baseline

1. Read [setup and Cargo](references/setup.md) for installs, release/toolchain mismatches, verification targets, or use of the bundled smoke fixture.
2. Identify intended preconditions, inputs and outputs, mutation effects, and proof coverage before editing. Check that callers can satisfy the precondition and that a wrong implementation would violate the postcondition. For conditional postconditions (e.g. `Some` only), specify the other branches when behavior requires them.
3. Keep runtime checks where unverified callers must enforce a precondition. A Verus contract or ghost assertion is not a runtime guard.

## 3. Implement and discharge

1. Use the project's `verus!` or supported opt-in attributes. Separate `exec fn` (runtime), `spec fn` (pure model), and `proof fn`/`proof {}` (erased reasoning). State effects over mathematical values (`int`, `nat`, collection views via `@`); separately prove ranges for executable machine arithmetic, casts, and indexing.
2. For invariants, mutation, termination, quantifiers or solver failures, read [proof repair](references/proofs.md). Start with the first failed obligation; find a concrete counterexample or isolate the missing fact. Use a proved local assertion or lemma, not an assumption or a weakened contract.

## 4. Verify coverage and report trust

1. Rerun the configured verifier over affected opted-in targets, relevant features, and verified dependencies without function/module filters, `--no-verify`, or `cargo verus focus`. Use `--no-cheating` where supported (Cargo root scoping in [setup](references/setup.md)); audit excluded items, `#[verus::trusted]` boundaries, axioms, external specifications/bodies and unverified callers even if it passes. Keep an existing trust policy explicit; never widen it to make verification pass.
2. Require the intended items were checked, zero verification errors, and explicit coverage of dependencies or named exclusions. Run relevant executable tests separately. Report verifier/toolchain, target/features, verified contract, tests and remaining assumptions. Do not infer total executable termination, absence of resource exhaustion, performance, or correctness outside the checked code and specifications from a green run.

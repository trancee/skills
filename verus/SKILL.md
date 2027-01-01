---
name: verus
description: "Verifies Rust with Verus. Use for setup, contracts, proof modes, invariants, quantifiers, Cargo proofs, or choosing Vermilion vs Charon/Aeneas. Don't use for Rust tests, Miri, or Lean-only proofs."
compatibility: "Verus release assets require the matching rustup toolchain; baseline Verus 0.2026.12.27.fb52791 uses Rust 1.100.1. Vermilion requires its own Verus fork and Lean pins; Aeneas requires matching Charon and backend pins."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "theorem-proving"
  source: "https://verus-lang.github.io/verus/guide/"
  sourceVersion: "verus-lang/verus release/0.2026.12.27.fb52791@fb5279106582f89d3b3124a4650f55c31780443c; ilyasergey/vermilion@7c83bbca96940538eb282a67ca923893e5aa0e06; AeneasVerif/aeneas@ab0f2177190919e93e9ad19ede397c239ab229eb"
  createdBy: "github-copilot/gpt-6.2-sol"
  createdAt: "2026-12-18T21:46:08+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:35+01:00"
---

# Verify Rust with Verus

## Purpose

Prove Rust code against Verus contracts without weakening the claim, and choose between Verus, Vermilion (Verus syntax, Lean proofs) and Charon/Aeneas (functional model).

## Prerequisites

Keep a project's existing pins. A release's `verus`, `cargo-verus`, `vstd` and solver belong together and need the exact Rust toolchain that `verus --version` asks for: 1.100.1 for the 0.2026.12.27 baseline. Read [setup and Cargo](references/setup.md) to install, upgrade or run a workspace.

## Limitations

Verus supports a subset of Rust; check the [feature list](https://verus-lang.github.io/verus/guide/features.html). A proof covers the selected code and its specification. It does not cover unverified callers, resource exhaustion, performance, or termination you have not proved.

## Choose the pipeline

| Goal | Use |
| --- | --- |
| Contracts in Rust source, proved by Z3 | Verus |
| Verus syntax, with obligations proved in Lean | [Vermilion](references/vermilion.md); needs its own Verus fork, not a stock release |
| Plain safe sequential Rust, proved as a functional model in Lean, F*, Rocq or HOL4 | [Charon/Aeneas](references/aeneas.md) |

These are separate translations, not backends for one intermediate form. A result from one does not carry over to another.

## Avoid false success

- **Zero verified items is not success.** Cargo checks a crate only if it sets `verify = true` under `[package.metadata.verus]`. `cargo build` and `cargo test` verify nothing.
- **Finish with an unfiltered run.** Drop function and module filters, `--no-verify` and `cargo verus focus`, and add `--no-cheating`. Then review `#[verus::trusted]`, `external_body`, external specifications and axioms yourself.
- **Contracts vanish at run time.** Keep a runtime check wherever unverified code can call the function.
- **Check that the contract says something.** Callers must be able to meet the precondition, and a wrong implementation must fail the postcondition. An `ensures` about only the `Some` case says nothing about `None`.
- **Do not repair a proof** with `assume`, `admit`, `external_body` or a weaker contract. See [proof repair](references/proofs.md).

## Example

Copy [half.rs](assets/half.rs) to a scratch directory:

```bash
verus --no-cheating half.rs
verus --no-cheating half.rs --compile
./half
```

Expect a nonzero verified count, zero errors and no runtime assertion failure. Then change `(n as int) <` to `(n as int) >=` in a copy. Verus must report a postcondition failure, not a syntax or setup error.

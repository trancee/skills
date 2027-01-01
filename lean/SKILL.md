---
name: lean
description: "Develops Lean 4 programs and proofs. Use for elan/Lake, Mathlib, formalization, tactic or term proofs, axiom audits, and elaboration errors. Don't use for Lean 3 migration or Lean manufacturing."
compatibility: "Baseline: Lean 4.37.1 and its bundled Lake through elan; respect each project's lean-toolchain and dependency manifest. Mathlib requires a compatible revision and caches. Axiom-audit helper: Python 3.9+. Sandboxed lake check/comparator require Linux and bubblewrap; other host/editor paths need separate verification."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "theorem-proving"
  source: "https://lean-lang.org/"
  sourceVersion: "Lean v4.37.1@6be762c4573d467cf3159beda61a8e74cc269a36; Mathlib v4.37.1@58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf; 4.37.0 reference/release notes and v4.37.1 Lake CLI/Mathlib toolchain pin inspected"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-18T15:57:54+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:04+01:00"
---

# Lean 4

## Purpose

Write Lean 4 programs and proofs, repair them across 4.35-4.37 changes, and report exactly what was checked.

## Prerequisites

Respect the project's `lean-toolchain` and `lake-manifest.json`; the baseline here is Lean 4.37.1. Read docs for that compiler version, not `/latest/`. Before repairing code after an upgrade, read [version changes](references/version-changes.md). For a Mathlib project, an axiom policy or an untrusted proof, read [Mathlib and trust](references/mathlib-trust.md).

## Limitations

The kernel checks the formal statement against its definitions and axioms. It does not check that the statement says what was meant, or that external software matches the model. *Functional Programming in Lean* and *Theorem Proving in Lean* were last seen targeting 4.33.0, so test their examples under your pin.

## Traps

- **Unbuilt modules look fine.** `lake build` covers only default targets. Build each changed module by name: `lake --wfail build +Pkg.Module`. `lake env lean File.lean` sets search paths but does not build missing imports.
- **A clean build can still depend on `sorry`.** An imported lemma can bring in `sorryAx`. Run `#print axioms` for every theorem you deliver.
- **Keep the statement.** Do not weaken or shadow the requested theorem to close it. Check for impossible hypotheses, truncating `Nat` subtraction and automatically bound variables.
- **`lake update` is not a repair command.** It can move dependency revisions and run package hooks.
- **Wrong compiler.** `elan show` explains the choice. A directory override can beat `lean-toolchain`, and `+toolchain` beats both.
- **Module system.** In files that start with `module`, a namespace does not export a declaration; use `public section` or `public`. Compile-time execution can need `meta import`. The editor may accept what a batch build rejects.
- **`partial` is opaque to the kernel.** It runs, but you cannot unfold it in proofs. Fix the termination measure instead. `partial_fixpoint` is a different feature that does give reasoning principles.
- **`#eval` is an observation, not a proof.** It rejects terms that depend on `sorry`; do not bypass that with `#eval!`.
- **Building runs code.** Lake files, imports, macros and `#eval` execute. Review untrusted or generated submissions before building, and use the sandboxed checks in the trust reference.

For slow code, measure the compiled program. Use `dbgTraceIfShared` to find an alias that forces a copy; `#eval` can share values differently.

## Example: smoke project

```bash
lake +leanprover/lean4:v4.37.1 new VerifiedDemo std
```

Copy [Verified.lean](assets/Verified.lean) into it and replace `Main.lean` with [the bundled one](assets/Main.lean). Add this to `lakefile.toml`, because Lake does not otherwise see the extra root:

```toml
[[lean_lib]]
name = "Verified"
```

Then run `lake --wfail build +Verified verifieddemo`. Expected results of `lake exe verifieddemo`:

| Arguments | Output | Exit |
| --- | --- | --- |
| `0` / `12` | `count=0` / `count=12` | 0 |
| `nope` | stderr `expected a natural number` | 1 |
| none | usage on stderr | 2 |

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/check-axioms.py` | `python3 scripts/check-axioms.py --project /path/to/VerifiedDemo --module Verified --theorem SkillDemo.count_append --json` | Builds the named module in a reviewed package, queries Lean, and reports assumptions outside `propext`, `Classical.choice`, and `Quot.sound` as failures. For Unicode or escaped identifiers, query Lean directly. |

The helper needs Python 3.9+. It is an ordinary build and axiom audit, not a sandbox, independent checker or statement comparison.

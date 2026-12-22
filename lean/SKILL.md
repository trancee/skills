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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Lean 4 programming and proof development

## Purpose

Develop Lean 4 programs and kernel-checked proofs, audit transitive axioms, and distinguish verified statements from observed runtime behavior and unverified external correspondence.

## Prerequisites

- Use the project's `lean-toolchain`, bundled Lake, and dependency manifest; read [setup and Lake](references/install-lake.md) for install, target, or pin issues. Align the editor with the terminal. Use [official Lean documentation](https://lean-lang.org/learn/) for that compiler, not a different `/latest/` release.
- Use Mathlib only when needed and match its revision, toolchain, and caches. Resolve bundled resources from the skill root; run Lake from the consumer's package root.
- The axiom helper needs Python 3.9+ and a trusted Lake executable. Sandboxed `lake check` and `lake comparator` need Lean 4.35+ and Linux with bubblewrap; see [proof validation and trust](references/proofs-mathlib-trust.md) before loading untrusted submissions.

## Step 1: Fix the contract and trust level

1. Identify the task: installation, existing package change, executable behavior, mathematical formalization, or validation of an untrusted proof. Read project instructions, `lean-toolchain`, Lake configuration, manifest, affected imports and declarations before changing them.
2. Record exact theorem statements, binders, hypotheses, type classes, definitions and intended informal meaning. Preserve the requested statement; proving a weaker, shadowed or vacuous proposition is not completion.
3. Separate Lean's formal model from the external program or system it describes.
4. Treat Lake configurations, imports, macros, tactics and `#eval` as executable code. Review ordinary project code before building. For untrusted/AI-generated proof submissions, use the sandboxed validation route and a trusted challenge when statement identity matters.

Gate: the target statement/runtime contract, toolchain selection and executable trust boundary are explicit.

## Step 2: Establish the package environment

1. Keep the existing pins unless migration is the task. Confirm `elan show`, `lean --version`, and `lake --version` from the intended package root.
2. New core-only smoke project -> generate with the chosen stable release:
   ```bash
   lake +leanprover/lean4:v4.37.1 new VerifiedDemo std
   ```
   In that disposable package, copy `assets/Verified.lean` to `Verified.lean` and replace generated `Main.lean` with `assets/Main.lean`. Add a `[[lean_lib]]` table with `name = "Verified"` to generated `lakefile.toml` so Lake recognizes this additional module root. Inspect the executable target name (expected `verifieddemo`), then run `lake --wfail build +Verified verifieddemo`; do not assume the default graph includes every file.
3. Run the configured executable with `0`, `12`, `nope`, and no arguments. Require respectively `count=0`/exit 0, `count=12`/exit 0, stderr `expected a natural number`/exit 1, and usage/exit 2. Confirm the list-count append theorem and axiom report from the same fixture.
4. Mathlib project -> use the Mathlib branch in [proof validation and trust](references/proofs-mathlib-trust.md); exercise [MathlibProof.lean](assets/MathlibProof.lean) there. Do not install Mathlib merely for examples covered by core/Std.

Gate: real Lean elaborates the proof fixture, native compilation completes, and the program's success/error paths execute as specified.

## Step 3: Implement the selected branch

1. Programming or elaboration problems -> read `references/programming-debugging.md`. Reuse imported data types and APIs, preserve totality and dependent invariants, separate pure logic from IO, and inspect concrete types before changing coercions/instances.
2. Proofs/Mathlib -> read `references/proofs-mathlib-trust.md`. Search existing declarations, check names/types/imports under the actual pin, inspect each goal and local context, then use term proofs or tactics appropriate to its structure.
3. Add small named intermediate lemmas when they clarify an invariant or induction hypothesis. Keep namespace/import/visibility conventions; narrow simplification sets where proof stability matters. Close every branch without `sorry`, `admit`, custom proof-bypass axioms or kernel-check disabling.
4. Recursion/metaprogramming/program verification -> follow the relevant versioned reference linked from the selected branch. Prove termination where required; keep `partial`, `unsafe`, native evaluation and experimental `vcgen` assumptions explicit rather than treating them as total kernel reduction.
5. Fix the first actual diagnostic at its source. Reduce ambiguous terms to explicit annotations or a minimal local example. Scope resource-limit changes to a justified computation; preserve theorem semantics and warnings.

Gate: every changed declaration elaborates with the intended type and all proof goals closed; executable cases and error behavior remain correct.

## Step 4: Check coverage, axioms and behavior

1. Build every changed module explicitly, then the repository's configured aggregate targets/test drivers. `lake env lean` supplies dependency search paths but does not build imports; a successful unrelated/default target cannot certify an omitted file.
2. Audit each delivered theorem's **transitive** assumptions with `#print axioms` or the helper below. Inspect and report the resulting axiom set.
3. Higher-assurance route -> use `lake check` for default-target export/kernel/axiom validation; use `lake comparator` against a trusted challenge when the exact theorem identity matters. Follow the trust reference for coverage, external checkers and exit statuses. A blocked check is not a rejected theorem or an accepted proof; keep the sandbox enabled.
4. Execute changed programs with meaningful positive, boundary and error inputs; observe stdout/stderr/exit codes. Check runtime behavior separately from theorem checking. Keep consumer tests only where they protect a real invariant or plausible bug.
5. Copy `assets/validation-report.md`; report exact toolchain/imports/targets, theorem statements, axiom sets, executed cases, checker results and remaining assumptions. Distinguish formal proof, runtime observation, and unverified external correspondence.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/check-axioms.py` | `python3 scripts/check-axioms.py --project /path/to/VerifiedDemo --module Verified --theorem SkillDemo.count_append --json` | Builds the named module in a reviewed package, queries Lean, and reports assumptions outside `propext`, `Classical.choice`, and `Quot.sound` as failures. For Unicode or escaped identifiers, query Lean directly. |

## Limitations

The kernel checks the elaborated proposition relative to its definitions and axioms, not its intended meaning or correspondence to external software. The helper is an ordinary build and axiom audit, not a sandbox, independent checker, or statement comparator. A successful check covers only included declarations; it does not replace execution checks for runtime code.

## Troubleshooting

- Wrong version/missing command -> inspect PATH, ELAN_HOME, project pin and overrides; follow installation reference before upgrading anything.
- Unknown import or incompatible `.olean` -> check root, exact module case, dependency versions and explicit import build; retain the manifest.
- Typeclass/coercion/metavariable errors -> use annotations, `#check`, `#print`, `#synth` and the current goal/context; repair the missing fact rather than broadening global instances.
- Unsolved goals/tactic failure -> inspect the first remaining goal, rewrite direction and induction generalization. Preserve the statement and use a proof-producing tactic supported by the imported environment.
- `sorryAx` or unexpected axiom -> inspect transitive dependencies and native/custom assumptions. Remove the incomplete proof or report the changed trust policy; warning suppression does not repair it.
- Checker unavailable, sandbox denied, timeout or native link failure -> report the exact environment failure and completed checks; do not disable isolation or label a load-only result as verified.

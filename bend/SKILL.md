---
name: bend
description: "Develops Bend 2 programs. Use for install, affine types, LAWS.bend/PROOF.bend, proof failures, CPU/GPU or JS builds, and C/JS FFI. Don't use for Bend 1/HVM, BendDAO, or Lean-only proofs."
compatibility: "Baseline: Bend 2.0.41 on Linux/glibc or macOS, arm64/x64; Windows through WSL. Native builds need clang 14+ (LLVM 19+ for GPU; Apple clang 17+), CUDA 12/13 on Linux or Metal on macOS. JavaScript effects may require Bun. BendTT verdict needs Lean 4.34.0 or a trusted built kernel. Proof-gate helper: Python 3.9+."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "theorem-proving"
  source: "https://bend-lang.com/"
  sourceVersion: "bendlang/bend v2.0.41@4196f030447ad669a56a6fefa061203d8d0c1d5b; pinned v2.0.40 guide and fixture evidence retained"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-17T20:59:14+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:20+01:00"
---

# Bend 2 development and proofs

## Purpose

Write Bend 2 modules, prove their laws with BendTT, or build and run the native, GPU or JavaScript target. Say separately what was proved and what ran.

## Prerequisites

- Use the project's Bend 2 pin with its matching Base and guide. Check it with `bend version`; there is no `--version`. See [installation](references/install.md).
- The `--verdict` kernel needs exactly Lean 4.34.0, or a trusted matching executable in `BENDTT`. The proof script needs Python 3.9+ on a POSIX host.
- Native and GPU targets need specific clang, CUDA or Metal versions. See [runtime](references/runtime.md).

## Before writing code

Bend 2 is not Bend 1/HVM, and its Python-like look misleads. There is no ordinary `if`, loop, trait, tactic or mutual recursion. Do not guess the syntax or the library:

```bash
bend guide
bend base --types
bend base Nat
```

- **Code, types, ownership, termination:** read [language](references/language.md).
- **Laws and proofs:** read [proofs](references/proofs.md).
- **Native, GPU, JS, effects, publication:** read [runtime](references/runtime.md). Also read `bend guide shaders` before parallel work and `bend guide effects` before a custom effect.

## Rules that matter most

- **`LAWS.bend` is the contract.** Change code and `PROOF.bend` to satisfy it. Do not weaken, narrow or shadow a law to make a proof pass. Draft laws only when asked.
- **`@unsafe` is not a proof fix.** It and foreign effects remove proof coverage from everything that depends on them.
- **`--check-only` also prints `ALL PROOFS CHECK`.** In 2.0.41 it adds `Use --verdict for mathematical validity.` Only `--verdict` runs the kernel, so record which command printed the line.
- **Check every entry point.** A verdict on one file says nothing about modules or laws it does not import.
- **`--check-only` is not a sandbox.** It does not run `main`, but hash and version imports can still download packages.
- **A fallback is not GPU evidence.** `!` can silently run on the CPU, and JavaScript always runs sequentially.
- **Do not publish unasked.** `--publish` uploads the source publicly and permanently.

## Example: smoke project

Copy [math.bend](assets/math.bend), [main.bend](assets/main.bend), [LAWS.bend](assets/LAWS.bend) and [PROOF.bend](assets/PROOF.bend) into one new directory, keeping the names. Then run there:

```bash
bend main.bend --check-only
bend PROOF.bend --verdict     # must print ALL PROOFS CHECK
bend main.bend                # sum=42
bend main.bend -o app && ./app
```

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/check-proofs.py` | `python3 scripts/check-proofs.py /path/to/project/PROOF.bend --bend /path/to/bend --timeout 120` | Runs the verdict from the proof entry's directory without running `main`; requires exit 0 and exactly `ALL PROOFS CHECK`. The deadline includes first-time kernel builds. Use a reviewed project and a trusted executable. |

## Diagnostics

- **Used twice:** since 2.0.41 the CLI reports file, line and column. A context row marked `(shadowed)` is not the active binder. Add `+` only to Data values that need copying; move reusable behavior to a top-level `def` or a closed template.
- **Termination or match error:** put the shrinking parameter first and match parameters in binder order. Move a computed scrutinee into a helper.
- **Missing Base or guide:** the executable was moved away from its sibling `bend2/` and `guide/`.
- **Kernel build failure:** this is an infrastructure failure, neither an accepted nor a rejected theorem.

## Limitations

`--verdict` rechecks translated terms. It does not check the parser, the translation or the backend. Proofs do not cover IO, FFI, GPU execution, F32 behavior or performance.

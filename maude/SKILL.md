---
name: maude
description: "Installs and models with Maude. Use for rewriting equations and rules, reachability, LTL, strategies, reflection, and symbolic narrowing. Don't use for FDA MAUDE or Tamarin protocols."
compatibility: "Baseline: Core Maude 3.5.1 with matching libraries. Official binaries: Linux x86_64 and macOS x86_64/arm64; Windows via WSL or separately verified build. Batch helper requires Python 3.9+."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "formal-modeling"
  source: "https://maude.cs.illinois.edu/manual/"
  sourceVersion: "Manual 3.5.1 (July 2025), Illinois project mirror; Maude3.5.1@7269fc720072a2cd8b7222736721ba26dd3752b2"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-14T15:49:23+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Maude executable specifications and analysis

## Purpose

Build and debug Maude functional or system modules and choose the analysis that answers the model question: data evaluation, sample execution, reachability, invariants, LTL, strategy control, or symbolic solutions. Route Tamarin security-protocol workflows to `tamarin-prover`; FDA MAUDE reports are unrelated.

## Prerequisites

- Use a pinned Maude release with its matching `prelude.maude` and `model-checker.maude`; only use a separately verified environment for Full Maude, strategy-aware model checking, SMT, or external proof tools. The batch helper requires Python 3.9+.
- Review the command file and its imports before running them. Files can execute commands and IO. For pure specifications, leave `-trust`, `-allow-files`, `-allow-dir` and `-allow-processes` off; these controls are not an OS sandbox. Use a disposable workspace and bound both the query and elapsed time.

## Limitations

A successful load, `true`, `No solution.`, or a matching transcript does not by itself establish a proof. Core Maude does not check equation termination, confluence, sort-decreasingness, or rule coherence merely by loading a module. A bounded or interrupted search cannot rule out witnesses outside the explored scope. For infinite-state systems, justify a sound abstraction or use a suitable external proof technique for unbounded claims. Running a strategy does not make ordinary `modelCheck` strategy-aware.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Use `scripts/run-maude.py` for ordered results, witness text, and diagnostics from a trusted command file. For example, copy [finite-state.maude](assets/finite-state.maude) and [smoke.maude](assets/smoke.maude) into one disposable directory. From the skill root, pass the copied command file and the real executable:

```bash
python3 scripts/run-maude.py /path/to/smoke.maude --maude /path/to/maude \
  --expect-result Bool=true --expect-result CounterState=q1 \
  --expect-result Bool=true --expect-result CounterState=q2 \
  --expect-result Bool=true --counterexamples 1 --require 'No solution.' --json
```

Inspect the printed reachability path as well as result values and the expected liveness counterexample.

The helper defaults cwd to the command file's parent; set `--cwd` only when imports require a different load root. Use `--timeout` to cap wall-clock time and `--json` to keep parsed evidence and the full transcript. It checks transcript evidence, not formal validity.

## Step 1: Define the semantics and claim

1. Record the model files/imports, initial states, state sort, environment/fairness assumptions, and required claim.
2. Separate equations/axioms (state equality and normalization) from rules (transitions). Record evidence or assumptions for the model obligations above.

Gate: the model semantics, analysis mode, scope, assumptions, and executable trust boundary are explicit.

## Step 2: Establish the executable environment

1. Install a deliberately selected release using the installation branch in `references/install-model-execute.md`; verify archive/source identity and run `maude --version` / `maude --help`.
2. Preserve the matching distribution libraries. Set MAUDE_LIB when needed and verify `prelude.maude` and `model-checker.maude` resolution from the actual cwd; a lone binary or stale prelude is not a valid setup.
3. New environment -> run the smoke fixture under [Available Scripts](#available-scripts).

Gate: the real interpreter loads matching libraries and executes reductions, rules, search, strategy, reflection, and both LTL verdict branches without diagnostics.

## Step 3: Build and debug the model

1. Pure functions/data -> use fmod/eq/ceq/membership declarations. Concurrent state change -> use mod/rl/crl. Keep constructors/sorts/variables and imported module ownership explicit; reuse prelude data modules instead of redefining incompatible arithmetic.
2. Use `parse in MODULE : term .` before execution when syntax is uncertain. Fix ambiguous mixfix/overload/sort errors; do not accept an error-kind result as valid domain data.
3. Encode intended algebraic equality using operator attributes such as assoc/comm/id, not looping equations. Inspect identity/AC matches, conditions, `[owise]`, `[nonexec]`, `frozen`, and equation evaluation strategies for semantic effects.
4. Exercise each changed equation/rule on positive and negative boundary inputs. Use explicit `in MODULE :`, labels, `show module MODULE .`, match/xmatch, and targeted traces to identify the first mismatch.
5. Require diagnostics-free actual evaluation: compilation is lazy, and Maude can exit 0 after parse warnings. Never hide diagnostics or add nonexec/frozen attributes just to make the run terminate.

Gate: changed declarations and transitions produce intended values/matches; unresolved typing/admissibility/coherence obligations remain named.

## Step 4: Select the analysis branch

1. Sample behavior -> bounded rewrite/frewrite; report it as one execution, not all reachable behavior.
2. Reachability/invariants -> read `references/search-model-checking.md`. Specify search arrow, solution/depth bounds, target predicate, and exhaustion status. Retrieve and replay witness paths.
3. LTL -> read `references/search-model-checking.md`. Define total state predicates, select the initial state and exact formula, verify finite reachable state space and normalization/coherence assumptions, and interpret counterexample prefix/cycle. Keep positive and negative controls to catch a vacuous or reversed property.
4. Strategies, unification/variants/narrowing, reflection, or SMT -> read `references/strategies-symbolic-meta.md` **only for the selected branch**. Check its executability/completeness/tool prerequisites before claiming results.
   Symbolic setup check -> run `assets/symbolic.maude`; confirm the B -> zero unifier, both concrete flip variants, and the narrowing goal unifier. Apply the reported accumulated substitution **and** goal unifier; a printed symbolic state alone is not the concrete witness.

Gate: the chosen command matches the requested semantics; bounds, fairness, state space, and evidence support exactly the reported claim.

## Step 5: Validate and report

1. Execute the changed model path and a meaningful counterexample or negative control. For automated runs, inspect the helper's verdict and raw interpreter output, including any diagnostics. Preserve the transcript.
2. Copy `assets/analysis-report.md`; report interpreter/manual/source identity, model equations/rules, analysis mode/formula, initial states, all bounds, exhaustion status, witnesses, assumptions, and unavailable evidence. Distinguish proven finite-model claims from bounded observations and external-tool obligations.

## Troubleshooting

- Missing prelude/import/library -> verify MAUDE_LIB, actual cwd, distribution version, and load path; follow the installation reference.
- Parse warning/ambiguous term/kind result -> inspect exact module/sorts/operator syntax and declarations; fix the first diagnostic before accepting later results.
- Reduction hangs -> check equations, conditions, AC/identity matches and evaluation strategy; rewrite-step bounds do not bound equation normalization.
- Missing transition -> inspect equations/coherence, frozen arguments, rule condition variables, labels, and nonexec/strategy restrictions.
- Search or LTL does not terminate -> check reachable state-space finiteness and bounds; stop with an explicitly incomplete claim rather than replacing the model secretly.
- Unexpected counterexample -> replay states/labels and predicate equations; distinguish a real model bug, property/fairness mismatch, and an unsound abstraction.
- Helper fails -> use --help, repair exact result/diagnostic mismatch, or provision the real executable; no fallback interpreter or suppressed warning is acceptable.

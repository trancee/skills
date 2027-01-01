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
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:20+01:00"
---

# Maude executable specifications and analysis

## Purpose

Write and debug Maude modules, and choose the analysis that answers the question. Use `tamarin-prover` for Tamarin security-protocol models. FDA MAUDE reports are unrelated.

## Prerequisites

- A pinned Maude with its own `prelude.maude` and `model-checker.maude`. Set `MAUDE_LIB` to that distribution if lookup fails; never mix libraries from another version. See [modeling](references/install-model-execute.md).
- Python 3.9+ for the script.
- Review command files before loading them: they can run system commands and IO. Pure specifications need none of `-trust`, `-allow-files`, `-allow-dir` or `-allow-processes`. Leaving those off is not a sandbox.

## Traps

- **Exit 0 is not success.** Maude can exit 0 after parse warnings. It also compiles lazily, so some warnings appear only when a term is reduced. Evaluate something and require a transcript without warnings.
- **Loading checks no semantics.** Termination, confluence, sort-decreasingness and rule coherence are your obligations. Name the ones the claim depends on.
- **Step bounds do not bound equations.** `rewrite [20]` still hangs on a looping equation. Set a wall-clock limit too.
- **`rewrite` shows one run.** Only an exhausted `search` or a completed `modelCheck` covers all behavior, and only for a finite reachable state space.
- **Turning a rule into an equation hides states.** Equations identify states; rules are transitions.
- **Ordinary `modelCheck` ignores strategies.** It checks the underlying rewrite theory.
- **A printed narrowing state is not the witness.** Apply the accumulated substitution **and** the goal unifier.

## Choose the analysis

| Question | Use | Read |
| --- | --- | --- |
| What does this term compute to? | `reduce` | [modeling](references/install-model-execute.md) |
| What could one run look like? | `rewrite`, `frewrite` | [modeling](references/install-model-execute.md) |
| Is a bad state reachable? Invariants, deadlocks | `search` | [search and LTL](references/search-model-checking.md) |
| Does something always or eventually hold? | `modelCheck` | [search and LTL](references/search-model-checking.md) |
| Controlled rule order, symbolic input, reflection, SMT | `srewrite`, `variant unify`, `vu-narrow`, `metaReduce`, `check` | The matching section of [symbolic analysis](references/strategies-symbolic-meta.md) |

Report the initial state, formula, bounds and whether the search was exhausted. Include a negative control, so that a vacuous or reversed property shows up.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

`scripts/run-maude.py` runs a trusted command file and checks ordered results, witness text and diagnostics. For example, copy [finite-state.maude](assets/finite-state.maude) and [smoke.maude](assets/smoke.maude) into one disposable directory. From the skill root:

```bash
python3 scripts/run-maude.py /path/to/smoke.maude --maude /path/to/maude \
  --expect-result Bool=true --expect-result CounterState=q1 \
  --expect-result Bool=true --expect-result CounterState=q2 \
  --expect-result Bool=true --counterexamples 1 --require 'No solution.' --json
```

The working directory defaults to the command file's parent; set `--cwd` only when imports need another root. `--timeout` caps elapsed time. `--json` keeps the parsed evidence and the full transcript. The script checks the transcript, not formal validity.

For symbolic setup, run [symbolic.maude](assets/symbolic.maude). Expect the unifier `B --> zero`, the concrete variants `one` and `zero`, and the narrowing goal unifier `@1:Bit --> zero`:

```bash
python3 scripts/run-maude.py /path/to/symbolic.maude --maude /path/to/maude \
  --require 'B --> zero' --require '@1:Bit --> zero'
```

## Diagnostics

- **Result has kind `[Sort]` instead of a sort:** the term is partial or stuck. Look for a missing equation, overload or membership.
- **Expected transition missing:** check `frozen` arguments, rule conditions, `nonexec`, and equations that normalize the left-hand side away.
- **Search does not finish:** check whether the reachable states are finite. Stop with an explicitly incomplete result; do not change the model silently.
- **Unexpected counterexample:** replay its states. It can be a model bug, a missing fairness assumption or an unsound abstraction.

## Limitations

`true`, `No solution.` and a matching transcript hold only for the given model, initial state and assumptions. A bounded or interrupted search proves nothing outside its bound. Unbounded claims about infinite-state systems need a justified abstraction or another proof method. Full Maude, strategy-aware model checking, SMT and external checkers need their own verified setup.

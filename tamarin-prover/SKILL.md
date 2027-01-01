---
name: tamarin-prover
description: "Verifies symbolic protocols with Tamarin. Use for setup, .spthy, SAPIC+, trace/equivalence/accountability proofs, or source chains. Don't use for primitive cryptanalysis or implementation proofs."
compatibility: "Tamarin Prover 1.12.0; Maude and Graphviz runtime dependencies; inspector requires Python 3.11+."
metadata:
  category: "formal-methods"
  author: "Philipp Grosswiler"
  tags: "formal-modeling"
  source: "https://tamarin-prover.com/manual/master/book/001_introduction.html"
  sourceVersion: "Tamarin Prover 1.12.0@82780bbaf3328a45f624ddb41e51bf75425f851c; latest release/manual/install checked 2026-10-06"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-10-06T14:44:36+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:58:28+01:00"
---

# Tamarin Prover

## Purpose

Model security protocols in Tamarin and prove trace, observational-equivalence or accountability properties without vacuous or misreported results.

## Prerequisites

Use Tamarin 1.12.0 with Maude up to 3.5.1 and Graphviz (`dot`). `brew install tamarin-prover/tap/tamarin-prover` brings its dependencies. On Windows, run inside WSL2. `tamarin-prover test` checks the installation. Read [modeling](references/modeling-verification.md) before writing custom equations, SAPIC+, equivalence or accountability models, and when sources stay open or proof search does not stop.

## Limitations

A verdict covers only the encoded model, its equations, restrictions and compromise rules. It does not establish computational security of primitives, implementation correctness or side-channel resistance. Proof search is undecidable, so a timeout is inconclusive, not a result.

## Run

Start new models from [theory-template.spthy](assets/theory-template.spthy), then run from the model's directory:

```bash
tamarin-prover --quit-on-warning --precompute-only model.spthy
tamarin-prover --quit-on-warning --prove=executability model.spthy
tamarin-prover --quit-on-warning --prove model.spthy
```

For the template, the last command ends with:

```text
executability (exists-trace): verified (2 steps)
fresh_value_not_revealed (all-traces): verified (2 steps)
```

**Read the summary; do not trust the exit code.** On 1.12.0, `--prove` exits 0 even when a lemma is `falsified` or `analysis incomplete`. In CI, require `verified` for every expected lemma. A misspelled `--prove=NAME` is only a well-formedness warning, which `--quit-on-warning` turns into exit 1.

`--parse-only` is not a model check. It also exits 0 for an unguarded lemma.

## Guard every quantified variable

A variable is unguarded unless it occurs in an action fact right after its quantifier. Tamarin rejects unguarded formulas ([manual](https://tamarin-prover.com/manual/master/book/007_property-specification.html)).

- Under `All`, the outermost operator must be `==>`, with the action facts on its left.
- Under `Ex`, the outermost operator must be `&`, with the action facts among its conjuncts.

```text
// Rejected: y occurs in no action fact
"All x y #i. Started(x) @ i ==> not (x = y)"

// Accepted
"All x y #i #j. Started(x) @ i & Started(y) @ j & #i < #j ==> not (x = y)"
```

The first form fails the "Formula guardedness" check with `unguarded variable(s) 'y'`. With `--parse-only`, that text appears only as a comment: `conversion to guarded formula failed`.

## Avoid vacuous proofs

- Prove an honest `exists-trace` lemma that reaches every claimed completion event **before** any safety lemma. If it is falsified, the safety results that depend on it mean nothing.
- A `restriction` removes traces from the whole model. Use it only for something the real system enforces, and prove a trace that passes through it.
- Reveal and compromise rules must release exactly the intended secrets. Each secrecy lemma must state whether compromise may come before, after or at any time.
- Injective authentication needs a uniqueness condition, not only a matching peer event.
- `sorry` in a proof means it is unfinished.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/inspect-model.py` | `python3 scripts/inspect-model.py --root /path/to/model.spthy --json --strict` | Reports a deterministic inventory and review findings; `--root` also accepts a directory. `--strict` makes warnings and errors fail the run. |

The inspector uses text heuristics. It neither parses the theory as Tamarin does nor proves anything.

## Interactive mode

`tamarin-prover interactive model.spthy` serves `http://127.0.0.1:3001` and loads theories from the model's directory. For a remote host, keep the server on loopback and use `ssh -L 3001:localhost:3001 HOST`; do not bind it publicly.

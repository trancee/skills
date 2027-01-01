# Laws and proofs

Sources: [guide, laws and proofs](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/guide/GUIDE.md#laws-and-proofs), [limitations](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/README.md#limitations), [BendTT kernel](https://github.com/bendlang/bend/blob/624dd9f4607cd29b0871a9b96d413bfb11e92f52/bend2/bendtt.lean).

## Files

`LAWS.bend` imports the implementation and states the law:

```python
law add_zero:
  for x: Nat
  {Math.add(x, 0n) == x : Nat}
```

`PROOF.bend` imports `./LAWS.bend as Laws` and defines `Laws.add_zero(x)`. It must import `Base` and `./math.bend as Math` again, because aliases do not carry over.

- Check `PROOF.bend`, not `LAWS.bend`. In 2.0.41, `LAWS.bend --check-only` exits 1 with `SOME PROOFS FAIL` and `1 TODO found`, even when the proof is complete in `PROOF.bend`.
- Bend refuses a `PROOF.bend` that sits beside `LAWS.bend` without importing it. That does not show that every intended law is reachable, so read the imports.
- Keep runtime effects out of the proof entry's imports.

Before proving, check that the law says enough. A sort needs element preservation as well as order, and a theorem about an unused pure helper says nothing about the IO wrapper. Report any problem with a law rather than editing it quietly.

## Terms

There are no tactics and no proof search. A proof is a definition whose type is the proposition.

- `{a == b : T}` is equality. `{==}` proves it only when both sides compute to the same term.
- `{a != b : T}` is equality-to-`Empty`, not a Bool comparison. For a contradiction, build `Empty` and close with an empty match.
- Match the quantified variable for cases. A recursive call on a smaller argument is the induction hypothesis.
- `%e : P` rewrites with `e : {a == b : T}`. In `P`, `_` marks the right side `b`, and the goal then has the left side `a` there. This direction is easy to get backwards.
- `exs y: T` needs a pair of witness and proof. A variable with `where P(y)` is a pair of value and evidence.
- `bend base Equal` lists `sym`, `trans` and `cong`.
- `?name` shows the goal and context. `?TODO` leaves it open. Close all of them before finishing.

The fixture's successor branch uses its recursive hypothesis:

```python
%Laws.add_zero(p) : {1n+Math.add(p, 0n) == 1n+_ : Nat}
{==}
```

## Checking

```bash
bend PROOF.bend --check-only      # Bend checker only
bend PROOF.bend --verdict         # rechecks with the BendTT kernel
bend PROOF.bend -o PROOF.bendtt   # writes the translation for review
```

- Require exit 0 and `ALL PROOFS CHECK` for the whole entry.
- With `--verdict`, every non-Base definition must be an accepted proof in the allowed fragment. Check effectful code separately.
- The translation to `.bendtt` has no correctness proof. For high assurance, compare it with the original law by hand.
- As a negative control in a disposable copy, leave a law open or break `Math.add`. The check must fail.

## What a verdict means

It establishes the elaborated proposition about Bend's semantics, for the selected definitions, kernel, Base and toolchain. It does not establish:

- that the law matches the intent;
- floating-point behavior: F32 is axiomatic, and NaN behavior can differ in the backend;
- anything that depends on `@unsafe`, `def f?` or foreign effects;
- IO, memory limits, GPU execution or compiler correctness.

If the checker and the kernel disagree, keep a minimal reproducer with exact output and report the failure.

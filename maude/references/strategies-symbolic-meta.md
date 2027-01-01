# Strategies, symbolic analysis, reflection and SMT

Read only the section you need. Baseline: Core Maude 3.5.1.

## Strategies

Put rules in a system module and control in an `smod` that imports it. Declare `strat name : ArgSorts @ SubjectSort .` (no arguments: `strat name : @ SubjectSort .`), then `sd name(args) := expression .`, or `csd ... if ... .`.

`srewrite [n] in MODULE : term using expression .` explores alternatives fairly. `dsrewrite` goes depth-first and can starve a branch. `n` limits solutions, not time or depth.

| Expression | Meaning |
| --- | --- |
| `label`, `top(label)` | Apply the rule anywhere / only at the root |
| `label[X <- value]` | Fix a rule variable |
| `alpha ; beta` | Sequence |
| `alpha \| beta` | Both alternatives, **not** a priority choice |
| `alpha or-else beta` | Run beta only if alpha has no result |
| `alpha ? beta : gamma` | beta on alpha's results; gamma on the original term if alpha fails |
| `alpha *`, `alpha +` | Zero or more / one or more times |
| `alpha !` | Repeat until alpha cannot apply; may diverge |
| `idle`, `fail` | Return the term / no result |
| `try(alpha)`, `test(alpha)` | Keep the original on failure / only test |
| `one(alpha)` | Keep the first result and **drop the rest** |
| `match p s.t. c`, `amatch` | Test the root / a subterm |
| `matchrew p by X using alpha` | Rewrite a matched part; see §10.1.2 for nesting |

- An explicit rule label can run a `nonexec` rule. `all` excludes `nonexec` rules, external objects and implicit rules.
- With `assets/finite-state.maude` loaded, `srewrite [1] in COUNTER-STRATEGY : q0 using reach-two .` gives `CounterState: q2`. It does not show that every unrestricted run gets there.
- Strategy-aware model checking needs a separate tool. Do not delete rules to imitate a strategy.

Sources: [§10.1](https://maude.cs.illinois.edu/manual/maude-manualch10.html#x78-16500010.1), [§10.2](https://maude.cs.illinois.edu/manual/maude-manualch10.html#x78-17000010.2), [§10.4](https://maude.cs.illinois.edu/manual/maude-manualch10.html#x78-17300010.4).

## Unification and variants

Choose the equality theory first:

- `unify [n] in M : t =? u .` works modulo operator axioms only. It **ignores** equations, memberships and rules.
- `variant unify [n] in M : t =? u .` also uses equations marked `[variant]`, and no others.
- Join several problems with `/\`.

Limits:

- Associative unification, with or without identity, can be incomplete; keep its warnings. An unsupported attribute does not mean that there is no unifier.
- `[variant]` equations must be unconditional, confluent, terminating, sort-decreasing and coherent, with a non-variable left side. `owise` is not allowed. `[variant nonexec]` equations are ignored with an advisory.
- Termination needs the finite variant property. Convergence does not imply it, and finishing for one term does not prove it.
- A bound on unifiers does not bound variant generation. Asking for a second unifier can diverge when only one exists.
- `get irredundant variants`, `irredundant unify` and `filtered variant unify` may need the full set before they print anything.
- A variant is a term **with its substitution**. Names starting with `#`, `%` or `@` are fresh variables; do not reuse them in input.
- A result is incomplete after a warning, timeout or cap, even if the last line says there are no more solutions.

`assets/symbolic.maude` shows `B --> zero` for both unifications. Its variants include the unreduced generic one, which is valid but not a concrete bit.

Sources: [§13.3](https://maude.cs.illinois.edu/manual/maude-manualch13.html#x86-19000013.3), [§13.4](https://maude.cs.illinois.edu/manual/maude-manualch13.html#x86-19100013.4), [§14.3](https://maude.cs.illinois.edu/manual/maude-manualch14.html#x92-20200014.3), [Ch. 14](https://maude.cs.illinois.edu/manual/maude-manualch14.html).

## Narrowing

Use narrowing when variables in the **initial state** must be instantiated to find a transition. Ordinary `search` only matches.

```maude
vu-narrow [1, 1] in BIT-STEP : cell(B:Bit) =>1 cell(one) .
```

The bounds are solutions and depth. The fixture returns `cell(flip(@1:Bit))`, accumulated `B --> @1:Bit` and goal unifier `@1:Bit --> zero`. Composed, the witness is `cell(zero)` to `cell(one)`. Replay it as a concrete rewrite.

- Only unconditional rules marked `[narrowing]` take part; others are silently ignored. Left sides cannot be bare variables, and coherence must be explicit. Rules with extra right-side variables need `[nonexec narrowing]` (§15.7). Frozen positions are excluded.
- Unmarked equations can simplify after a step, but the manual says that this combination is not complete in general. Name the §15.3 hypotheses if you claim completeness.
- `=>!` means irreducible under **narrowing**, which is stronger than having no ground rewrite.
- `{path}` keeps the derivation for `show path STATE-NUMBER .`. `{fold}`, `{vfold}` and `{filter,delay}` differ; read §15.6.3–15.6.5. Folding does not guarantee termination.
- A bounded negative result proves nothing. Even an exhausted one needs the completeness hypotheses.

Sources: [§15.3](https://maude.cs.illinois.edu/manual/maude-manualch15.html#x96-21600015.3), [§15.5](https://maude.cs.illinois.edu/manual/maude-manualch15.html#x96-21800015.5), [§15.6](https://maude.cs.illinois.edu/manual/maude-manualch15.html#x96-21900015.6), [§15.7](https://maude.cs.illinois.edu/manual/maude-manualch15.html#x96-22600015.7).

## Reflection

Import `META-LEVEL`. `upModule('MODULE, false)` gives the module's own statements; `true` flattens its imports.

- **`upTerm(t)` normalizes `t` first.** To study a redex, build the metaterm yourself:

  ```maude
  reduce in COUNTER-META :
    downTerm(getTerm(metaReduce(upModule('COUNTER-DATA, false),
      'twice[upTerm(3)])), 0) == 6 .
  ```

  Expected `Bool: true`.
- `metaReduce` returns a `ResultPair`; use `getTerm` and `getType`. `metaRewrite(Module, Term, Bound)` bounds rules, not equations. `metaSearch(Module, Initial, Target, Condition, Qid, Depth, Index)` counts its index from zero; see §17.6.6 for the arrow encoding.
- These operations are partial. A bad representation leaves the call unreduced, which is not a result. Handle `noParse`, `ambiguity` and failure values.
- **`downTerm(metaTerm, fallback)` hides errors** by returning the fallback. Choose a fallback that cannot be a valid answer.

Sources: [Ch. 17](https://maude.cs.illinois.edu/manual/maude-manualch17.html), [§17.6.1](https://maude.cs.illinois.edu/manual/maude-manualch17.html#x114-25000017.6.1), [§17.6.2](https://maude.cs.illinois.edu/manual/maude-manualch17.html#x114-25100017.6.2), [§17.6.6](https://maude.cs.illinois.edu/manual/maude-manualch17.html#x114-25500017.6.6).

## SMT

Official binaries link Yices2; CVC4 is a source-build option. A package may have neither: one Homebrew 3.5.1 build warned `No SMT solver linked at compile time.`, answered `undecided` to both queries below, and still exited 0. Load the matching `smt.maude` and test both outcomes before relying on it:

```maude
check in INTEGER : I:Integer > 0 .                      *** sat
check in INTEGER : I:Integer > 0 and I:Integer < 0 .    *** unsat
```

- The sorts `Boolean`, `Integer` and `Real` are not Maude's `Bool`, `Int` and `Rat`. Real constants contain a slash. Do not add subsorts or operators to these signatures.
- Stay within quantifier-free Boolean and linear integer or rational formulas. Nonlinear input may parse, which does not mean it is supported. The manual warns that validation and error handling are limited.
- No answer or `unknown` establishes nothing. `unsat` for the negation shows validity of that formula, not an invariant of the rewrite system.

Source: [Ch. 16](https://maude.cs.illinois.edu/manual/maude-manualch16.html).

# Reachability, invariants and LTL

Exhaustive search and model checking terminate only if the reachable state space is finite. A finite datatype is not enough evidence on its own: unbounded collections, IO or data growth in rules can still create infinitely many states. The built-in model checker also needs purely equational rule conditions.

Sources: [coherence §5.3](https://maude.cs.illinois.edu/manual/maude-manualch5.html#x40-670005.3), [invariants Ch. 11](https://maude.cs.illinois.edu/manual/maude-manualch11.html), [Kripke structures §12.2](https://maude.cs.illinois.edu/manual/maude-manualch12.html#x84-18100012.2).

## Search

| Arrow | Target |
| --- | --- |
| `=>1` | Exactly one rule step |
| `=>+` | One or more |
| `=>*` | Zero or more, including the initial state |
| `=>!` | States with no further rule step (deadlocks) |
| `=>#` | States with several distinct successors |

`search [n, m] in MODULE : initial =>* pattern such that condition .` caps solutions at n and depth at m; `[, m]` caps depth only. After loading `assets/finite-state.maude`:

```maude
search [1, 5] in FINITE-COUNTER : q0 =>* q2 .
show path 2 .
show path labels 2 .
show search graph .
```

`show path` takes the **state number printed in the solution**, not the solution's position. Here the state is 2, with labels `advance-0` and `advance-1`. Run it before another search replaces the graph.

Source: [search §5.4.3](https://maude.cs.illinois.edu/manual/maude-manualch5.html#x40-710005.4.3).

## Invariants

Search for a violation with `=>*`, so that a bad initial state is caught:

```maude
search in FINITE-COUNTER : q0 =>* bad .
```

It prints `No solution.` because all three reachable states were explored. For deadlocks, use `=>!` with a variable of the whole state sort, such as `S:CounterState`.

- **Witness found:** a real violation in the model. Replay its path.
- **No solution, search exhausted:** supports the invariant for these initial states, given the executability assumptions. This holds even with `search [1]`, because zero matches never reach the solution cap.
- **No solution at a depth bound, or interrupted:** only a bounded observation.

## LTL

Load `model-checker.maude`. A wrapper imports `SATISFACTION`, puts the state sort below `State`, and defines `_|=_` so that it reduces to a Bool for every relevant state. See `COUNTER-PROPS` and `COUNTER-CHECK` in the fixture. Evaluate each predicate on a positive and a negative state first:

```maude
reduce in COUNTER-PROPS : bad |= safe .                  *** false
reduce in COUNTER-PROPS : q0 |= at-q2 .                  *** false
reduce in COUNTER-CHECK : modelCheck(q0, [] safe) .      *** true
reduce in COUNTER-CHECK : modelCheck(q0, <> at-q2) .     *** counterexample
```

The last one fails because q0 -> q1 -> q0 can repeat forever. Reaching q2 in some run does not mean that every run reaches it.

Operators: `[] p` always, `<> p` eventually, `O p` next, `p U q` until (q must happen), plus `~`, `/\`, `\/` and `->`.

- `modelCheck` covers **all** paths. Fairness is not assumed; write it into the formula or the model. The fairness of `frewrite` does not carry over.
- A deadlocked state gets a self-loop, so it counts as an infinite path.
- `counterexample(Prefix, Loop)` is a finite prefix and a cycle that repeats forever. Each `{State, RuleName}` is a state and its outgoing rule; `nil` is an empty prefix. `show path` does not print it.

Sources: [LTL §12.1](https://maude.cs.illinois.edu/manual/maude-manualch12.html#x84-18000012.1), [modelCheck §12.3](https://maude.cs.illinois.edu/manual/maude-manualch12.html#x84-18200012.3).

## Existential witnesses (LTL+)

`MODEL-CHECKER+` adds an outer `A` or `E`. `E` returns a witness lasso or false. It is not nested CTL.

```maude
mod COUNTER-WITNESS is
  including COUNTER-PROPS .
  including MODEL-CHECKER+ .
endm
reduce in COUNTER-WITNESS : modelCheck+(q0, E (<> at-q2)) .
reduce in COUNTER-WITNESS : modelCheck+(q0, A ([] safe)) .
```

**Parenthesize the inner formula.** Released 3.5.1 does not parse `E <> p` or `A [] p`.

Source: [LTL+ §12.6](https://maude.cs.illinois.edu/manual/maude-manualch12.html#x84-18500012.6).

## Abstraction of infinite-state systems

Adding equations to shrink the state space is sound only if they preserve the predicates, protect Bool, normalize consistently and keep the rules coherent. A safety invariant then transfers to the concrete model, but an abstract counterexample can be spurious. Liveness, fairness and next-step properties do not transfer automatically. Core Maude does not include the termination, confluence or sufficient-completeness checkers.

Source: [abstractions §11.4](https://maude.cs.illinois.edu/manual/maude-manualch11.html#x81-17800011.4).

# Modeling decisions and stuck proofs

## Terms and equations

- `~n` is fresh, `$A` and quoted constants are public and known to the attacker, `%n` is a natural-number counter the attacker can guess, and `#i` is a time point.
- A `private` function symbol stops the attacker from applying it. It does not make the result fresh.
- User-defined equations must be convergent and have the finite variant property. Tamarin does not prove either. Since 1.10.0 it prints `Subterm Convergence Warning` for equations that are not subterm convergent.
- That warning also makes `--quit-on-warning` abort. If you have separate evidence for convergence and the finite variant property, record it, drop the flag for that theory, and check by hand that no other warning appears.
- Use the same arity, capitalization and persistence for a fact everywhere. `Fact` is consumed; `!Fact` is not.

## SAPIC+

Use one top-level process. The translation generates rules and restrictions, so review them before adding handwritten rules.

**Recheck models proved before 1.12.0.** SAPIC `let` now evaluates a destructor by all its equations, including those whose result is not a variable, such as `verify` from `dest-signing`. Earlier versions could silently take the `else` branch ([changes](https://github.com/tamarin-prover/tamarin-prover/blob/develop/CHANGES)). In 1.12.0, macros also apply to lemmas and restrictions.

## Equivalence and accountability

- `--diff` checks a sound approximation that needs a strict one-to-one match between rules. Failure can come from the approximation and is not proof that the protocols differ. Support for restrictions is limited.
- An accountability lemma generates several conditions. Verify all of them, including the replacement property. It does not establish authentication.

## Open source chains (partial deconstructions)

Inspect raw and refined sources, and find the premise and rule behind each open chain. Then try, in order:

1. Add message tags or sorts that the implementation really enforces.
2. Add an `In` only for a value the attacker can truly construct, and prove executability again.
3. Write a `[sources]` lemma that states where the term can come from, and prove it.
4. Use `--auto-sources` to generate a candidate. Inspect and prove `AUTO_typing`, then confirm that the chains close.

Do not delete the premise, weaken the lemma or add a restriction just to make the search stop.

## Search that does not stop

Prove the executability and sources lemmas on their own first. Then open one lemma in interactive mode and find the constraint that repeats; XOR, Diffie-Hellman and looping state facts are common causes. Choose a heuristic or tactic for that constraint. `--bound` gives `analysis incomplete`, not a proof.

For each claim, keep the theory digest, the Tamarin and Maude versions, the exact options and the saved proof or attack trace. When an attack appears, map each step to the protocol before deciding whether the protocol or the model is wrong. Fix that, not the lemma.

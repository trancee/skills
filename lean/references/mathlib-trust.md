# Mathlib setup and proof trust

## Mathlib

**Existing project:** keep its toolchain and manifest. Fetch matching caches with `lake exe cache get`; that command comes from Mathlib, not from Lean.

**New project on current Mathlib** (this follows Mathlib's own toolchain, which may not be a stable Lean release):

```bash
lake +leanprover-community/mathlib4:lean-toolchain new MyMathlibProject math
```

**New project on stable 4.37.1:** run `lake +leanprover/lean4:v4.37.1 new MathDemo lib`, add this to `lakefile.toml`, then run `lake update` once:

```toml
[[require]]
name = "mathlib"
git = "https://github.com/leanprover-community/mathlib4.git"
rev = "v4.37.1"
```

The tag resolves to `58f6e1abecd1dd1ec62c854c5c1d0aa266502bcf` and pins Lean 4.37.1. The update hook may download caches; `MATHLIB_NO_CACHE_ON_UPDATE=1` skips that.

To test the setup, copy `assets/MathlibProof.lean` to the package root, add a `[[lean_lib]]` named `MathlibProof`, and run:

```bash
lake exe cache get Mathlib.Tactic.Ring
lake --wfail build +MathlibProof
```

Give the cache command a **module name**. The path `Mathlib/Tactic/Ring.lean` does not exist in a downstream package. Under 4.35.0 the fixture reported the axioms `[propext]`; check again under your pin.

On a cache miss, check the revision and toolchain, then build from source. `.olean` files work only with the compiler version that wrote them. Do not use `--unsafe` caches to get a green build.

## What each check establishes

| Check | Establishes | Does not establish |
| --- | --- | --- |
| Clean build of the named module | The theorem elaborates and its proof checks | That dependencies are complete |
| `#print axioms Full.Name` | Every transitive assumption | That the statement is the intended one |
| `lake check` (4.35+) | Default targets replay through the kernel in a sandbox with only standard axioms | Statement identity, or files outside the default targets |
| `lake comparator` (4.35+) | The named statements match a trusted challenge, with permitted axioms | That the challenge itself is right |
| `--paranoid` on either | All bundled external checkers agree | Freedom from specification errors |

The standard axioms are `propext`, `Classical.choice` and `Quot.sound`. `sorryAx` means the proof is incomplete. Any other axiom makes the result conditional, so say so.

`decide +native` and `bv_decide` add `_native` axioms and trust the compiler. Ordinary `decide` does not. The bundled helper rejects native axioms on purpose.

## Sandboxed checks

`lake check` and `lake comparator` need Linux with working bubblewrap and user namespaces. If the sandbox is missing or times out, there is no verdict. Do not add `--inadvisably-no-sandbox` to get one.

- Write the comparator challenge independently, in a trusted place. `comparator.json` names `challenge_module`, `solution_module`, `theorem_names` and `permitted_axioms`.
- Comparator exit codes: 0 accepted; 1 rejected, build failed or axiom not permitted; 2 environment unavailable.
- `--from-export` checks the export you supply, not that it came from the current source.
- From 4.37, both commands accept `--json`. Still check the exit status.

Source: [validating proofs](https://lean-lang.org/doc/reference/4.37.0/ValidatingProofs/).

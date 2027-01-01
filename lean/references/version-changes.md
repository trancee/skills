# Changes that break or silently alter code

Read the entry for each version you cross.

## 4.37 ([notes](https://lean-lang.org/doc/reference/4.37.0/releases/v4.37.0/))

- **`grind` has one total branch budget, `branches`, default 1024.** A smaller value lowers the limit; raise it only above 1024. It replaces `splits`: positive `splits` values are now ignored, and `splits := 0` still turns splitting off. Before 4.37 the limit was 9 case splits along each branch.
- Exceeding it fails with "has failed after reaching the threshold" and names the limit, for example `branches := 5`. `grind +verbose` then shows the failed goal.
- A new `epr` tactic handles a decidable first-order fragment through `bv_decide`. Audit its axioms like any native proof.
- If `rw [f]` exposes a `have` or `let` and `split` then fails on a dependent condition, try `dsimp only` after the rewrite, or use `simp only [f]`.
- `vcgen +jp` verifies code shared after a conditional only once. Replace the removed `simplifying_assumptions [...]` with `vcgen [...] simp [...]`.
- `IO.Process.spawn` throws when the command cannot start or the working directory is missing. On older Unix releases this could look like a child exiting with 255. `IO.Process.binOutput` handles binary data.
- `WellFounded.fix` now depends on `Classical.choice`. Re-audit proofs that were meant to be constructive.

## 4.36 ([notes](https://lean-lang.org/doc/reference/4.36.0/releases/v4.36.0/))

- `Float` `min` and `max` propagate NaN and order `-0.0` below `0.0`. Use `Float.minimumNumber` or `Float.maximumNumber` to get the non-NaN argument.
- `Lean.Json.parse` rejects duplicate object keys, compared after unescaping. It used to keep the last value.
- `String` order is defined on UTF-8 bytes. The order is the same, but proofs that unfolded to character lists need `String.toList_lt_toList_iff`.
- `simp [← p]` is an error when `p` is a simproc or simp extension.
- The `leanArts` facet is deprecated and now means `irArts`. Choose `elabArts` or `irArts`.
- The compiler rejects `withPtrEq` unless it can rule out a miscompilation from erased types. `withPtrEqUnsafe` is only for `unsafe` code.
- Verso docstrings reject tab indentation, and `[`, `^` or tabs in link and footnote names.
- `bv_decide +uf` supports uninterpreted functions over `Bool` and `BitVec`. `grind` gained a new normalizer that is not the default; do not switch to it just for the upgrade.

### `vcgen` (experimental)

- `import Std.WP` supplies it. `Std.Do` tactics such as `mintro` and `mspec` are deprecated.
- `throws` clauses follow `ensures`. **An exception layer you do not mention has postcondition `⊥`**, so leaving out `throws` promises that no such exception occurs.
- Rename `WP.wpTrans` to `WP.trans`, and the parameter `EPred` to `EPosts`.

## 4.35 ([notes](https://lean-lang.org/doc/reference/4.35.0/releases/v4.35.0/))

- `vcgen` replaces the deprecated `mvcgen`.
- `constructor` on a disjunction warns; write `left` or `right`.
- `Lean.trustCompiler` is gone. Native proofs have used dedicated `_native` axioms since 4.29.
- `lake check` and `lake comparator` are new.

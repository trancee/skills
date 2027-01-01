# Vermilion: Verus annotations, Lean proofs

Links pin Vermilion `7c83bbca96940538eb282a67ca923893e5aa0e06`.

- **Scope.** Only the [supported sequential fragment](https://github.com/ilyasergey/vermilion/blob/7c83bbca96940538eb282a67ca923893e5aa0e06/docs/support.md). Ghost memory, raw pointers, cells, statics and concurrency are out. If one function is refused, success on its neighbors says nothing about it.
- **Build.** Install the [prerequisites](https://github.com/ilyasergey/vermilion/blob/7c83bbca96940538eb282a67ca923893e5aa0e06/docs/development.md), which include Clang with C++17 and libc++. Then `./scripts/build.sh` fetches the pinned Lean and Mathlib and builds the Verus fork. A stock Verus release lacks the export hook.
- **Try it.** From the checkout root, `./examples/m1-pipeline/run.sh` should pass. `./examples/m1-diagnostics/run.sh` is invalid on purpose and should show a Lean error mapped to the Rust source.
- **`--no-verify` is intended here.** Verus only parses, types and mode-checks. The verdict comes from Lean, not Z3.

Work as in the [tutorial](https://github.com/ilyasergey/vermilion/blob/7c83bbca96940538eb282a67ca923893e5aa0e06/docs/TUTORIAL.md):

1. Read `generated/`, but edit only the matching file in `proofs/`. Leave statements and markers alone.
2. Put helper lemmas between `vrml:user:begin` and `vrml:user:end`. Your text survives regeneration only while the statement hash matches.
3. A stale hash means that the goal changed, so prove it again. Also supply required type-class evidence, such as a `Decidable` instance.
4. Run the target again with `--manual-proofs` when you rely on completed proof files.

Accept only a fresh verdict for every function, obligation and evidence block in scope, with no `sorry`, refusal, empty result or skipped check. Audit the Lean axioms. Lean checks the emitted statements. It does not check that they match the Rust code or that every condition was emitted; see [trust](https://github.com/ilyasergey/vermilion/blob/7c83bbca96940538eb282a67ca923893e5aa0e06/docs/trust.md).

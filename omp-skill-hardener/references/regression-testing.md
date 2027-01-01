# Hardening regression

The regression must separate the observed failure from the approved behavior. Keep the real scenario, redacted. An easy synthetic prompt proves nothing.

Start from `assets/regression-test.json` (spec version 1). Paths are relative to `--root`, files are UTF-8, and patterns are Python multiline regular expressions.

## Red, then green

1. Write structural and behavioral assertions before the edit.
2. Run them on the old files. At least one material assertion must fail. If a replay of the old state would destroy work, use the cited pre-fix session plus the structural rule that is still missing.
3. Apply the approved edit.
4. Run with `--skip-replay`; it must pass.
5. Run the affected replay. It must read the target skill and pass.
6. Run existing evaluations of neighboring behavior.

## Runner

It calls `omp -p --mode json --no-session --no-title` with a skill filter, forces a read of the target, and uses `--root` as working directory. A run fails without `read skill://name` or final assistant text.

Use `--model` only for a model-specific failure and `--timeout` for a slow replay. A fake or cached OMP executable is acceptable only to test the runner itself.

## Assertions

Assert a decision, refusal, order, boundary or omission. Assert exact wording only if it is a contract. Structural checks alone are not enough.

If a replay fails only sometimes, find the cause. Rerun once, and only for an identified transient. If it stays unstable, sharpen the rule or report that there is no reliable regression, and do not record a fix.

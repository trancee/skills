---
name: kotlin-binary-compatibility
description: "Validates Kotlin ABI. Use for checkKotlinAbi, updateKotlinAbi, apiCheck, apiDump, API filters, KMP target coverage, published artifacts, and migration. Not for source or runtime compatibility."
compatibility: "Kotlin library with a supported Gradle/Kotlin/JDK tuple for the chosen validator; Python 3.11+ for the inspector."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlinlang.org/docs/gradle-binary-compatibility-validation.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e; binary-compatibility-validator 0.18.2@534b4eb256fdf5625ab1047d3091670308c84f04 (2026-09-02)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:24:21+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:16+01:00"
---

# Kotlin binary compatibility

## Purpose

Enable Kotlin ABI validation, review dump changes, set filters and target coverage, or migrate from `binary-compatibility-validator`. Use `kotlin-gradle` for general build alignment.

## Prerequisites

Find the exact KGP version and the published targets first: task names, `check` wiring and the DSL depend on the version. The legacy plugin 0.18.2 needs Gradle 6.1.1+ and Kotlin 1.6.20+.

## Limitations

A dump shows signature changes. It does not prove source compatibility, runtime behavior, or the safety of changed inline bodies and constants already copied into consumers. ABI inferred for a target the host cannot compile is not verified.

## Choose a validator

- New adoption: use the validation built into the Kotlin Gradle plugin (KGP 2.2.0+). It is still experimental and needs `@OptIn(ExperimentalAbiValidation::class)`.
- Existing `binary-compatibility-validator` build: keep it unless migration is requested. It is in maintenance mode.

## Built-in validation by KGP version

| | 2.2.0 to 2.3.10 | 2.3.20 and 2.3.21 | 2.4.0 and later (checked through 2.5.20-Beta1) |
| --- | --- | --- | --- |
| Enable | `abiValidation { enabled.set(true) }`; default is `false` | same | `abiValidation()` or `abiValidation { }`; using `enabled` is a compile error |
| Compare | `checkLegacyAbi` | `checkKotlinAbi` | `checkKotlinAbi` |
| Overwrite reference | `updateLegacyAbi` | `updateKotlinAbi` | `updateKotlinAbi` |
| Create current dump | `dumpLegacyAbi` | `internalDumpKotlinAbi` | `internalDumpKotlinAbi` |
| Run by `check` | no; add the dependency yourself | yes, when `enabled` is `true` | yes, when `abiValidation` is called |
| Filter blocks | `excluded { }`, `included { }` | `exclude { }`, `include { }`; old names are compile errors | same as 2.3.20 |
| Reference directory | `legacyDump { referenceDumpDir }` | same | `referenceDumpDir` directly in `abiValidation` |
| Unsupported targets | `klib { keepUnsupportedTargets }` | same | `keepLocallyUnsupportedTargets`; the `klib` block is a compile error |
| Inspected binaries | compilation output | same | selectable with `binariesSource` |
| `variants { }` | available | compile error | compile error |

`checkLegacyAbi` and `updateLegacyAbi` still exist from 2.3.20 through 2.5.20-Beta1. They log a deprecation warning and run the new task. `dumpLegacyAbi` has no alias. Use the new names in builds and CI.

The official guide still shows `excluded {}` and `included {}`. In the KGP sources both are deprecated with level `ERROR` from 2.3.20, so use `exclude {}` and `include {}`.

In 2.2.0 through 2.3.21, tasks are skipped while `enabled` is `false`, so the build passes without checking anything.

Sources: [2.3.20 notes](https://kotlinlang.org/docs/whatsnew2320.html), [2.4 compatibility guide](https://kotlinlang.org/docs/compatibility-guide-24.html), [2.5.0 extension source](https://github.com/JetBrains/kotlin/blob/v2.5.0/libraries/tools/kotlin-gradle-plugin-api/src/common/kotlin/org/jetbrains/kotlin/gradle/dsl/abi/AbiValidationExtension.kt).

## Enable and create the baseline

Enable it in every published module; there is no root-level switch. For 2.4.0+:

```kotlin
kotlin {
    @OptIn(org.jetbrains.kotlin.gradle.dsl.abi.ExperimentalAbiValidation::class)
    abiValidation()
}
```

```bash
./gradlew :library:updateKotlinAbi
./gradlew :library:checkKotlinAbi
```

Run update and check in separate invocations. Requesting both together failed Gradle's implicit-dependency validation on KGP 2.4.10 with Gradle 9.6.1.

Read the whole first dump and commit it with the configuration. Fix accidental public API through visibility before adding a filter.

## Review a dump change

Any difference fails the check, including compatible additions. Classify every changed line before running the update task, and never let CI update the reference automatically.

Changing `fun parse(id: Int): String` to take `Long` replaces the JVM descriptor:

```diff
- parse(I)Ljava/lang/String;
+ parse(J)Ljava/lang/String;
```

Compiled callers fail to link even though their source may still compile. Adding a parameter with a default value also replaces the descriptor. `@PublishedApi internal` declarations are part of the ABI.

Kotlin 2.5 makes `@IntroducedAt` stable; it generates overloads for optional parameters added later. Check those overloads in the dump and test a caller compiled against the old version.

To prove the setup works, remove one public member, confirm that `check` fails with that line, then restore it.

## References

- Filters, Android, unsupported targets and transformed artifacts: [built-in validation](references/kgp-built-in.md).
- The `apiCheck`/`apiDump` plugin: [legacy validator](references/legacy-validator.md).
- Moving from the plugin to KGP: [migration](references/migration.md).

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate validator settings and reference dumps before enablement or migration. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

- Check passes after a real break: look for `enabled` left at `false`, `validationDisabled`, missing `check` wiring before 2.3.20, a broad filter, or a target that the host only infers.
- `Expected file with ABI declarations '...' does not exist`: no reference dump is committed for that module or target.
- Legacy validator reports `Unsupported class file major version 69`: its bytecode reader does not support JDK 25 class files. This was seen with 0.18.1 on JDK 25; JDK 21 worked. 0.18.2 was not tested.
- Dump changes without source changes: compare Kotlin version, host, targets and `rootProject.name` before updating.

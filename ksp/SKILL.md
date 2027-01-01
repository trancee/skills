---
name: ksp
description: "Use for KSP plugin wiring (JVM/Android/KMP), processors, generated sources, rounds, incrementality, kapt/KSP1 migration or task/provider failures. Not for compiler plugins or source rewriting."
compatibility: "KSP 2.3.16 is KSP2-only, versioned independently of Kotlin, and enforces KGP 2.2.10+ and Gradle 8.13+. Android requires AGP 8.12.0+; built-in Kotlin needs AGP 9.0.0-alpha14+. Intersect these floors with the project's KGP/AGP/Gradle/JDK support. Helper requires Python 3.11+."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "kotlin-codegen"
  source: "https://kotlinlang.org/docs/ksp-overview.html"
  sourceVersion: "KSP 2.3.16@e05a7d250c6d7765e49f060cf534a9a24d3f3f95"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T22:40:37+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:29:27+01:00"
---

# KSP

## Purpose

Apply KSP processors or write them. Use `kotlinpoet` for emitting Kotlin source and `kotlin-gradle` for unrelated build problems.

## Prerequisites

KSP versions have been independent of Kotlin since 2.3.0; the old `<kotlin>-<ksp>` format is gone and so is KSP1. Remove `ksp.useKSP2`.

| Since | Requires |
| --- | --- |
| [2.3.15](https://github.com/google/ksp/releases/tag/2.3.15) | Gradle 8.13+, KGP 2.2.10+; on Android AGP 8.12.0+, or 9.0.0-alpha14+ with built-in Kotlin |
| [2.3.12](https://github.com/google/ksp/releases/tag/2.3.12) | AGP 8.12.0+ announced as the minimum |

Kotlin itself may need more: 2.5.0 requires Gradle 8.14+. Processor authors need Kotlin 2.2+ to compile against the current KSP API. Skip 2.3.13, where library symbols vanish during concurrent runs ([google/ksp#3286](https://github.com/google/ksp/issues/3286), fixed in 2.3.14).

## Limitations

KSP sees declarations and types, never statements or expressions, and it can only add files, not edit them. Passing on JVM proves nothing about the other targets a processor serves. A Java annotation processor works under KSP only if the library ships a KSP version.

## Gradle configurations

- **Multiplatform:** never use plain `ksp(...)`. It was deprecated in 2.3.10 and has failed the build since 2.3.12 with `The 'ksp' configuration is deprecated in Kotlin Multiplatform projects. Please use target-specific configurations like 'kspJvm' instead.` `ksp.allow.all.target.configuration=true` turns that back into a warning for a migration. Plain `ksp` is still correct in single-platform modules.
- Names follow the target, not the source set: `kspJvm` (not `kspJvmMain`), `kspJvmTest`, `kspIosArm64`. Android KMP tests use `kspAndroidHostTest` and `kspAndroidDeviceTest`. `kspCommonMainMetadata` processes common code only.
- A KSP task exists only where a processor is configured. A custom target name changes the suffix, so list them with `./gradlew :module:dependencies`.
- Do not add `build/generated/ksp` as a source directory. KSP registers its output, and adding it again causes duplicate classes or stale files.
- Common-code output generated again in every intermediate source set: try the experimental `ksp.experimental.metadata.own.sources.only=true`. Upstream sources stay resolvable but leave `getAllFiles()`.
- AGP built-in Kotlin reporting an implicit dependency on KSP output is fixed in [2.3.16](https://github.com/google/ksp/releases/tag/2.3.16). Update before wiring tasks by hand.
- Before 2.3.16, the coroutines bundled with KSP could override the version a processor declared, causing linkage errors. 2.3.16 removes it from the classpath, so a processor that uses coroutines should declare them itself.
- KSP runs in the Gradle daemon. Set its heap with `org.gradle.jvmargs` and debug with `-Dorg.gradle.debug=true`.

Example, one processor on two targets:

```kotlin
dependencies {
    add("kspJvm", project(":processor"))
    add("kspIosArm64", project(":processor"))
}
```

## Rounds

- From the second round on, `getSymbolsWithAnnotation` and `getNewFiles` cover only newly generated files plus symbols you deferred; `getAllFiles` still returns everything. So a registry must collect names across rounds and be written once in `finish()`. [Multi-round processing](https://kotlinlang.org/docs/ksp-multi-round.html).
- KSP symbols, types and resolvers are valid for one round. Keep only names, paths and options in processor fields.
- Return symbols from `process()` only when another generated file could complete them. Errors in classpath types or bad user input never resolve; log those at the offending node.
- Creating the same package, file name and extension twice fails.
- `validate()` checks more than most processors need, and can defer a symbol for an unrelated broken type. Check the specific types you use.

## Incremental builds

- `aggregating = false`: the output depends only on the files passed to `Dependencies`. `aggregating = true`: any new or changed file can affect it.
- Example: one adapter per annotated class is isolating, with its source file passed in. A registry of all adapters is aggregating even though it is one file. Marking the registry as isolating compiles, then leaves removed adapters in it.
- To find the cause of stale or excessive output, set `ksp.incremental.log=true` and read `kspDirtySet.log` and `kspSourceToOutputs.log` in `build/kspCaches/<source set>/logs/`. Then compare an incremental output tree with a clean one.
- Since 2.3.14, an incremental run with no dirty files skips the processor. Do not rely on its side effects.
- Since 2.3.16, `ksp.classloader.cache.processors` is on by default, so static state in a processor is shared between modules in a build. Set it to `false` to confirm such a bug, then move the state into the processor instance.
- Since 2.3.16, changing a library's top-level function, property or `const val` reprocesses affected files.
- `ksp.project.isolation.enabled=true` forces the output registration used with isolated projects. `ksp.experimental.psi.resolution` is experimental and can crash.

## Processor upgrades

Read [backing fields and context parameters](references/processor-api.md) when a processor handles field annotations, Java fields or context parameters. Also check these when upgrading:

- 2.3.14: an annotation used with no arguments still lists its vararg parameter in `arguments`, and array defaults in `defaultArguments` no longer fall back to an empty array on the JVM only.
- 2.3.16: compiled Java library files and their annotations report `Origin.JAVA_LIB`. A filter on `Origin.JAVA` alone now skips them.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Identify KSP plugin/compilation wiring, providers, generated output, and round or incremental risk sites. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

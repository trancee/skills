---
name: kotlin-power-assert
description: "Instruments Kotlin assertions. Use for Power-assert Gradle/Maven setup, KMP selection, missing diagrams, runtime intrinsics, @PowerAssert, soft assertions, and CallExplanation. Not for test design."
compatibility: "Gradle or Maven with compiler, Power-assert plugin, and runtime on one Kotlin version. The inspector uses uv, Python 3.11+, and inline defusedxml dependencies."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "test-design"
  source: "https://kotlinlang.org/docs/power-assert.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e (2026-12-02)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T17:43:53+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:31+01:00"
---

# Kotlin Power-assert

## Purpose

Choose which assertion calls are transformed, diagnose missing value diagrams, or publish assertion APIs that support Power-assert. Use `kotlin-gradle` for build alignment and `kotlin-multiplatform` for target hierarchy.

## Prerequisites

Know the exact Kotlin version and which module and compilation compile each call site. The plugin and its runtime are Experimental; get acceptance before exposing them from a library.

## Limitations

Functions are selected by name, not by overload. The plugin does not enable JVM assertions. Callers without the plugin get no explanation.

## Version differences

| Kotlin | Selection of compilations | Runtime library and `@PowerAssert` |
| --- | --- | --- |
| before 2.4.0 | `includedSourceSets` (source-set names) | not available |
| 2.4.0 to 2.4.10 | `includedSourceSets` | available; added automatically to transformed compilations |
| 2.4.20 and later (checked through 2.5.0) | `compilationFilter` (compilation names); `includedSourceSets` is deprecated | available |

A nonempty `includedSourceSets` overrides `compilationFilter` without a message. Remove it when you move to the filter.

## Gradle setup

Apply the plugin in the module that compiles the calls, with the same version as Kotlin:

```kotlin
plugins {
    kotlin("jvm") version "2.5.0"
    kotlin("plugin.power-assert") version "2.5.0"
}

@OptIn(org.jetbrains.kotlin.gradle.ExperimentalKotlinGradlePluginApi::class)
powerAssert {
    functions = listOf("kotlin.assert", "kotlin.test.assertTrue", "kotlin.test.assertEquals")
}
```

- Setting `functions` replaces the default `kotlin.assert`, so list it again if you need it. Use fully qualified names without parentheses. Member functions include the class name, such as `com.example.AssertScope.assert`.
- A function qualifies only if an overload accepts a `String` or `() -> String` as its last parameter. Functions annotated with `@PowerAssert` need no entry.
- `addRuntimeDependency.set(false)` stops adding `kotlin-power-assert-runtime`; the build must then provide the matching version.
- For Maven, read [Maven setup](references/maven.md).

## Select compilations

The default `PowerAssertCompilationFilter.TESTS` matches only compilations named exactly `test`. It misses Android test variants such as `debugUnitTest` (KT-68534) and custom test compilations. `ALL` also transforms production code and adds the runtime there.

```kotlin
compilationFilter.set(PowerAssertCompilationFilter { it.name == "test" || it.name.endsWith("UnitTest") })
```

Compilation names are `main`, `test` and Android or custom names. The guide's example filters on `commonMain` and `jvmMain`; those are source-set names, and the JVM, JS and Native compilations do not have them.

## Write assertions

Put the whole expression inside the call. A Boolean computed earlier shows only its final value.

```kotlin
val items = listOf("red", "blue")
kotlin.test.assertTrue(items.size == 3, "Expected three items")
```

The failure must show the custom message and `items.size` as `2`. The message alone means the call was not transformed.

- JVM `assert` throws only with `-ea`. Use `require` or `check` when the condition must always be enforced.
- Operands skipped by `&&` or `||` have no value in the diagram.
- Diagrams print values, including secrets. Do not put secrets in assertions.
- Do not compare complete diagrams in tests; check for the important fragments.

To publish your own assertion functions or soft assertions, read [library integration](references/library-integration.md).

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate Power-assert plugin, runtime, and compilation selection before edits. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

- No diagram: check the plugin in the caller's module, the compilation name, the function name, and the last-parameter rule, in that order.
- `NotImplementedError: Intrinsic property! Make sure the Power-Assert compiler plugin is applied to your build.`: the module that contains the annotated function was compiled without the plugin, or `PowerAssert.explanation` is read outside an annotated function.
- Maven transforms nothing: both the `<plugin>power-assert</plugin>` entry and the `kotlin-maven-power-assert` dependency are required.
- Kotlin 2.5.0 fixes compiler crashes for `assert()` around a context-parameter call (KT-88179). Three chained `?:` operators in one assertion still crashed the JVM backend until 2.5.20-Beta1 (KT-90478); split the expression.

Sources: [guide](https://kotlinlang.org/docs/power-assert.html), [2.5.0 Gradle extension](https://github.com/JetBrains/kotlin/blob/v2.5.0/libraries/tools/kotlin-power-assert/src/common/kotlin/org/jetbrains/kotlin/powerassert/gradle/PowerAssertGradleExtension.kt).

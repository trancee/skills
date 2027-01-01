---
name: kotlin-gradle
description: "Configures Kotlin Gradle builds. Use for KGP/AGP/JDK alignment, compilerOptions, toolchains, dependencies, source sets, generated sources, caches, daemons, reports, and variants. Not for Maven."
compatibility: "Gradle wrapper and a supported KGP/AGP/JDK tuple; Python 3.11+ for the inspector."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlinlang.org/docs/gradle.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:42:58+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# Kotlin Gradle

## Purpose

Change or diagnose Kotlin Gradle build configuration, especially upgrades. Use `kotlin-multiplatform` for targets, hierarchies and variant publication. Detekt, Dokka, Kover, Spotless, ABI validation and benchmarks have their own skills.

## Prerequisites

Know the wrapper, KGP, AGP and daemon JDK versions, and which file owns each of them. Check the [live compatibility table](https://kotlinlang.org/docs/gradle-configure-project.html) before changing a pin.

| KGP | Gradle | AGP |
| --- | --- | --- |
| 2.5.0 | 8.14–9.8.1 | 8.8.2–9.4.1 |
| 2.4.20–2.4.21 | 7.6.3–9.7.0 | 8.5.2–9.3.1 |
| 2.4.0–2.4.10 | 7.6.3–9.5.0 | 8.5.2–9.1.0 |
| 2.3.20–2.3.21 | 7.6.3–9.3.0 | 8.2.2–9.0.0 |

## Limitations

A plugin that resolves outside these ranges is not thereby supported. The inspector reads files statically; it does not evaluate convention plugins or select variants.

## Upgrading to Kotlin 2.5

These changes break or alter builds that were clean on 2.4 ([what's new](https://kotlinlang.org/docs/whatsnew25.html), [compatibility guide](https://kotlinlang.org/docs/compatibility-guide-25.html)):

- **The JDK running the compiler must be 17 or later.** That is the Gradle daemon JDK. `jvmToolchain()` does not change it; set `JAVA_HOME` or `org.gradle.java.home`. `-Xallow-pre-17-runtime-jdk` suppresses the error in 2.5.0 only and stops working in 2.5.20. Bytecode can still target older JVMs.
- **Loading KGP more than once fails the build** (previously a warning). Declare the plugin once with a version and `apply false` in the root, `buildSrc` or a convention build, and omit versions in subprojects.
- Language versions 2.0 and 2.1 are removed; 2.2 warns.
- The `kotlin-js` plugin is removed. Use the Multiplatform plugin with `js()`.
- `kotlin-android` and `androidTarget` with the Android application or library plugins are deprecated whatever the AGP version. Move to AGP 9 built-in Kotlin; KMP libraries use `com.android.kotlin.multiplatform.library`.
- `kotlin.mpp.freeCompilerArgsForSourceSet.<name>` is deprecated. Use the `compilerOptions.freeCompilerArgs` DSL.
- JS, Wasm and metadata now compile through the build tools API. To isolate a regression, set `kotlin.js.runViaBuildToolsApi=false`, or the `wasm` or `metadata` equivalent. Compiler caches now live for the whole build session, so daemon memory rises slightly.
- New source errors: implicitly using a type from a module you do not depend on (add that dependency), and mutating a Java collection annotated `@Unmodifiable`. A standalone `error` expression directly before a local class or function is now parsed as a modifier.
- `!!` on an intersection type now infers a more precise type, for example `Number` instead of `Any`. This can change the binary signature of public declarations that have no explicit type.
- `1..2 == 1..2 step 1` is now true in both directions, and range `hashCode()` values changed. Check sets and maps that mix ranges and progressions.
- `NodeJsRootExtension` properties are replaced by `NodeJsEnvSpec` and `WasmNodeJsEnvSpec`, which are set per project rather than in the root.

### Unused return value checker

Since 2.5.0 the checker is stable and runs by default in `check` mode, so builds with `allWarningsAsErrors` can start failing on `RETURN_VALUE_NOT_USED`. In this mode it reports only marked functions: most of the standard library, lambda `invoke()` calls, and declarations under `@MustUseReturnValues` (on a file or class). Java `@CheckReturnValue` annotations from Error Prone, SpotBugs, JetBrains and Spring count too.

Fix a report by using the result, writing `val _ = call()`, or putting `@IgnorableReturnValue` on the function. Overrides inherit the rule of the base declaration.

To adopt it gradually, keep only this diagnostic as a warning with `-Xwarning-level=RETURN_VALUE_NOT_USED:warning`, or set the mode:

```kotlin
import org.jetbrains.kotlin.gradle.ExperimentalKotlinGradlePluginApi
import org.jetbrains.kotlin.gradle.dsl.ReturnValueCheckerMode

@OptIn(ExperimentalKotlinGradlePluginApi::class)
kotlin {
    returnValueCheckerMode = ReturnValueCheckerMode.Full               // treat all project functions as marked
    returnValueCheckerModeForTests = ReturnValueCheckerMode.Disabled   // defaults to the main mode
}
```

Details: [checker docs](https://kotlinlang.org/docs/unused-return-value-checker.html).

## Compiler options

- Lower levels override higher ones: extension, then target, then compilation or task. When an option seems ignored, look for a task-level override.
- To see what reached the compiler, run the exact compile task with `--debug` and find `Kotlin compiler args:` (JVM, JS, Wasm) or `Arguments =` (Native). Debug logs can contain secrets.
- Migrating `-Xjvm-default`: `all-compatibility` becomes `jvmDefault = ENABLE`, `all` becomes `NO_COMPATIBILITY`, `disable` becomes `DISABLE`.

Example: replace `freeCompilerArgs.add("-opt-in=kotlin.ExperimentalStdlibApi")` with the typed option, then confirm it in the compile task's arguments:

```kotlin
kotlin { compilerOptions { optIn.add("kotlin.ExperimentalStdlibApi") } }
```

## Toolchains and JVM targets

- Without a toolchain or explicit alignment, Kotlin can emit JVM 1.8 bytecode while the Gradle module metadata still requires the daemon's JDK. Check both the class files and the published `org.gradle.jvm.version` attribute.
- On `Inconsistent JVM-target compatibility`, align `jvmTarget` with Java's `targetCompatibility`. Setting `kotlin.jvm.target.validation.mode` to `warning` or `ignore` only hides the mismatch.
- Downloading a missing toolchain JDK on Gradle 8.0.2+ needs a resolver plugin in settings.

## Source sets and dependencies

- Register generated Kotlin with `kotlin.sourceSets.getByName("main").generatedKotlin.srcDir(taskProvider)` (experimental). It carries the task dependency and marks the files as generated for IDEs; a plain path does neither.
- An explicit stdlib dependency suppresses the one KGP adds, so its version can drift.
- `kotlin.build.archivesTaskOutputAsFriendModule=false` is a documented escape for circular friend-module dependencies, not a default.
- A custom configuration that resolves `kotlin-gradle-plugin` must set the Gradle plugin API and JVM attributes, or no variant matches. `--info` prints `Using Kotlin Gradle plugin <variant> variant`.

## Daemon, caches and reports

- If the Kotlin daemon is unreachable, compilation silently falls back to another strategy. Set `kotlin.daemon.useFallbackStrategy=false` in CI to fail instead.
- Different Kotlin daemon JVM arguments across modules start several daemons. Precedence rises from inherited Gradle arguments to `kotlin.daemon.jvm.options`, `kotlin.daemon.jvmargs`, the extension, then the task.
- `kotlin.build.report.output` (`file`, `single_file`, `json`, `http`, `build_scan`) gives the reason a build was not incremental. `single_file` also needs `kotlin.build.report.single_file`; `json` needs `kotlin.build.report.json.directory`. HTTP reports can send project properties, paths and secrets.
- `kotlin.incremental=false` and `-Dkotlin.caching.enabled=false` are diagnostic comparisons, not fixes.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate version pins, compiler options, and Gradle properties before configuration changes. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

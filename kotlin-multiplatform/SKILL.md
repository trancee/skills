---
name: kotlin-multiplatform
description: "Use for KMP targets (Android/JVM/JS/Wasm/Native), source-set hierarchies, expect/actual, dependencies, target tests, publishing or variant failures. Not for Compose UI or Apple framework interop."
compatibility: "Kotlin Multiplatform plugin 2.5.0 fully supports Gradle 8.14–9.8.1, AGP 8.8.2–9.4.1, and Xcode 27.0. Target build/test support depends on host. Helper requires Python 3.11+."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "kotlin-tooling"
  source: "https://kotlinlang.org/docs/multiplatform/get-started.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T15:40:43+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# Kotlin Multiplatform

## Purpose

Configure, migrate, test and publish Kotlin Multiplatform modules. Use `kotlin-gradle` for toolchains, compiler options and the general Kotlin 2.5 upgrade list, `kotlin-native-apple-interop` for frameworks and cinterop, and `compose-multiplatform` for shared UI.

## Prerequisites

Know the KGP, Gradle, AGP and Xcode versions, the hosts available for each target, and the real consumers if you publish. Check the [compatibility guide](https://kotlinlang.org/docs/multiplatform/multiplatform-compatibility-guide.html) for every KGP version you cross.

| KMP plugin | Gradle | AGP | Xcode |
| --- | --- | --- | --- |
| 2.5.0 | 8.14–9.8.1 | 8.8.2–9.4.1 | 27.0 |
| 2.4.20–2.4.21 | 7.6.3–9.7.0 | 8.5.2–9.3.1 | 26.4 |
| 2.4.0–2.4.10 | 7.6.3–9.5.0 | 8.5.2–9.1.0 | 26.4 |

## Limitations

Compiling common metadata or resolving the JVM variant proves nothing about Native, JS or Wasm. Gradle skips targets the host cannot build, so a green `allTests` can hide untested targets. Report those as unverified.

## Targets by version

- **Android:** use `com.android.kotlin.multiplatform.library` with the `android {}` block, and keep the app in a separate module. KGP 2.5.0 warns about `androidTarget` with the Android application or library plugins on any AGP version; 2.3.10 had suppressed that warning for AGP 8.
- **Apple and macOS:** 2.5.0 rejects `macosX64`, `tvosX64`, `watchosX64` and `watchosArm32`, and no longer supports Intel Mac hosts. Stay on an earlier Kotlin if you need either.
- **`androidNative*`:** deprecated with a warning since 2.5.0.
- **Wasm:** stable since 2.5.0, except JavaScript interop, the Component Model and `@WasmImport`/`@WasmExport`. `wasmJs` no longer needs `@ExperimentalWasmDsl`; the old `wasm()` target is gone.
- **JS:** the `kotlin-js` plugin is removed in 2.5.0. Use `js()` here.
- **Several similar targets,** such as two `jvm("…")`: an error since 2.1.0, except for JS. Split them into separate Gradle projects.

## Java in KMP

- Java source sets (`src/jvmMain/java`, `src/jvmTest/java`) exist by default since 2.1.20. `withJava()` warns from then on and is an error from 2.5.0.
- Gradle's Application plugin does not work with KMP from Gradle 8.7. Use the Kotlin plugin's experimental JVM executable DSL or a separate JVM module.
- The Java test fixtures plugin fails with Kotlin 2.1.20 on Gradle above 8.7; 2.1.21 fixes it.

## Hierarchy and expect/actual

- One manual `dependsOn` edge turns off the default hierarchy template. Call `applyDefaultHierarchyTemplate()` first if you need both.
- The template has no shared source set for JVM plus Android, several JVM targets, or several JS targets.
- Name platform files with a suffix: `Platform.kt` in common and `Platform.jvm.kt` in `jvmMain`. If both are `Platform.kt` and contain top-level declarations, both compile to `PlatformKt` and the JVM build fails with a duplicate class.
- Expected classes are Beta and need `-Xexpect-actual-classes` to silence the warning. An interface plus an `expect fun` factory avoids that.
- A custom compilation's default source set is not connected to `main`. `associateWith(main)` adds the outputs and `internal` visibility.
- Since 2.5.0, an `expect annotation` whose actual is a typealias can cause `REPEATED_ANNOTATION` if the same annotation is already on that expression.

Example: to add JS to a JVM library that reads configuration through `java.nio.file.Path`, have the parser in `commonMain` take text. Read the file in `jvmMain` and get the text from the browser in `jsMain`. Run the same parser tests on both targets and test each input path separately.

## Tests

- Android source sets are `androidHostTest` and `androidDeviceTest`; device tests must be enabled explicitly.
- Browser tests: Karma is deprecated. The experimental Playwright DSL covers `js` since 2.4.20 and `wasmJs` since 2.5.0, and downloads the browsers itself. It cannot share a target with `testTask { useKarma {} }`:

```kotlin
import org.jetbrains.kotlin.gradle.ExperimentalJsTestDsl

kotlin {
    wasmJs {
        browser {
            @OptIn(ExperimentalJsTestDsl::class)
            test { chromium(); firefox(); webkit() }
        }
    }
}
```

## Publishing

- Consumers depend on the root coordinate, whose metadata points to one artifact per target. Publishing the root without every target leaves broken references.
- Publish all coordinates from one host and one run. Repositories such as Maven Central reject duplicates.
- Android variants are not published unless you configure them.
- Non-Mac hosts can produce Apple klibs only if the module has no cinterop or CocoaPods dependency. Final binaries and Apple tests always need macOS.
- Publish to a local repository first and resolve a real consumer for each target.
- Experimental in 2.5.0: `publicationFormat.set(KotlinPublicationFormat.KOTLIN_ARCHIVE)` in `kotlin { publishing {} }`, or `kotlin.publicationFormat=KOTLIN_ARCHIVE`. It bundles everything except the JVM and Android artifacts into one `.kar`. The release notes say all projects can already consume it but name no minimum Kotlin version, so test your oldest supported consumer first ([details](https://kotlinlang.org/docs/whatsnew25.html#new-publication-format-for-kotlin-multiplatform-libraries)).
- Kotlin 2.5.0 cannot consume klibs built by compilers older than 1.6.0.

## Build speed

By default, any change in common code recompiles the whole JVM or Android compilation of that module. Since 2.5.0 the experimental property `kotlin.jvm.enableIncrementalCompilationOfCommonSources=true` recompiles only the affected files.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Map declared targets, hierarchy, dependencies, tests, and publications before checking effective Gradle variants. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

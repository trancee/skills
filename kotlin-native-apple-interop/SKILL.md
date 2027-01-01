---
name: kotlin-native-apple-interop
description: "Use for Kotlin/Native Apple frameworks/XCFrameworks, Swift export, cinterop/CocoaPods/SwiftPM, API mapping, lifetimes or link errors. Not for SKIE, Swift-only code or Android JNI."
compatibility: "Apple framework linking, cinterop against Apple SDKs, Xcode integration, and Swift consumer verification require macOS with a Kotlin-compatible Xcode. Native library import is Beta. Helper requires Python 3.11+."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "native-interop"
  source: "https://kotlinlang.org/docs/native-objc-interop.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T15:28:38+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:21:03+01:00"
---

# Kotlin/Native Apple interop

## Purpose

Export Kotlin to Swift or Objective-C, import Apple or C libraries, and integrate or distribute the resulting frameworks. Use `skie` when SKIE is applied, `kotlin-multiplatform` for target setup, and `xtool` for building or deploying iOS apps without Xcode.

## Prerequisites

An Apple silicon Mac with the Xcode version in the [KMP compatibility table](https://kotlinlang.org/docs/multiplatform/multiplatform-compatibility-guide.html): Xcode 27.0 for Kotlin 2.5.0, 26.4 for 2.4.x, 26.0 for 2.3.x.

- Kotlin 2.5.0 drops Intel Mac hosts and rejects `macosX64`, `tvosX64`, `watchosX64` and `watchosArm32`. Check required slices and CI hosts before upgrading.
- Platform libraries are generated from the Xcode version the compiler supports. A newer Xcode can break third-party cinterop completely; an older one can produce missing or leaked system types.
- Apple targets with third-party cinterop cannot be cross-compiled from Linux or Windows.

## Limitations

A successful Kotlin build proves neither that Swift compiles nor that the app links, launches on the minimum OS, or releases objects. The generated header or Swift interface is the authority on what Swift sees, so diff it before and after changes and build a small Swift consumer.

## What Swift sees (Objective-C export)

[Interop reference](https://kotlinlang.org/docs/native-objc-interop.html). Surprises worth checking:

- **Errors:** an exception not listed in `@Throws` terminates the app, including from a non-suspend function with no `@Throws`. A suspend function without `@Throws` passes only `CancellationException` to Swift. Swift `throws` functions are not imported as throwing Kotlin functions.
- **Suspend:** functions appear as completion handlers and as Swift `async`. Completion can run off the main thread.
- **Names:** Objective-C has no packages. Two exported classes with the same simple name get renamed by an algorithm that is not stable. Make names unique or set `@ObjCName`.
- **Hiding and refining:** `@HiddenFromObjC` removes a declaration. `@ShouldRefineInSwift` exports it with a `__` prefix for a Swift wrapper.
- **Generics:** only class generics survive, not functions or protocols. An unbounded `T` looks nullable in Swift; declare `T : Any` to avoid it.
- **Enums:** a Swift `switch` needs a `default`.
- **Boxing:** function types box primitive parameters and results, and a `Unit` result becomes `KotlinUnit`, not `Void`. Nullable primitives become `KotlinInt` and similar.
- **Value classes:** not properly supported in headers.
- **Strings and collections:** converted on each crossing. Use `NSString` or `NSArray` only if that copy is a measured cost.
- **KDoc:** exported by default. To turn it off, set `exportKdoc.set(false)` in the framework block with `@OptIn(ExperimentalKotlinGradlePluginApi::class)`. A dependency's KDoc needs `-Xexport-kdoc` when that dependency is compiled.

Example: Swift must handle a missing user. In Kotlin, declare `@Throws(UserNotFound::class) fun load(id: String): User`. Then call it from a Swift test with `try` for a missing ID, and separately check that no other exception type can escape, because that would end the process.

## Swift export (Beta since Kotlin 2.5.0)

[Swift export](https://kotlinlang.org/docs/native-swift-export.html) generates Swift directly instead of an Objective-C header. It is not a drop-in replacement: its API is not callable from Objective-C, and it needs iOS or tvOS 18, macOS 15 or watchOS 11, and Xcode 16 or later.

- **CocoaPods is not supported.** If the module uses `kotlin("native.cocoapods")`, first move to a local Swift package and ship that, then migrate to Swift export as a separate step. [Migration guide](https://kotlinlang.org/docs/native-swift-export-migration-guide.html).
- SKIE and KMP-NativeCoroutines act on the Objective-C framework only. Replace their Swift APIs in each target you migrate. Until then, `skie` lists which SKIE version supports your Kotlin version.
- Both exports can exist in one Gradle module, but never link both into one Xcode target: that brings in two Kotlin runtimes. Migrate one Xcode target at a time.
- The pre-2.5 DSL changed: `swiftExport {}` is now `export { swift {} }`, `flattenPackage` is `rootPackage`, and the compiler-argument `configure` block is gone.
- Direct `api` dependencies are exported fully. `implementation` and transitive ones appear only where they leak into the public API. Calling `configure()` for a dependency outside that graph, or having two modules with the same Swift name, fails the build.

```kotlin
import org.jetbrains.kotlin.gradle.swiftexport.ExperimentalSwiftExportDsl

kotlin {
    iosArm64()
    iosSimulatorArm64()
    export {
        @OptIn(ExperimentalSwiftExportDsl::class)
        swift {
            moduleName = "Shared"
            rootPackage = "com.example.shared"
            xcodeIntegration {}
        }
    }
}
```

With `xcodeIntegration`, the Xcode Run Script phase must call `embedSwiftExportForXcode` instead of `embedAndSignAppleFrameworkForXcode`. Use `swiftPackageIntegration {}` instead to generate a Swift package with no Gradle build phase. In 2.5.0 that does not work if the project itself imports Swift packages (planned for 2.5.20, [KT-90005](https://youtrack.jetbrains.com/issue/KT-90005)). Setup: [docs](https://kotlinlang.org/docs/native-swift-export-setup.html).

## Frameworks and XCFrameworks

```kotlin
import org.jetbrains.kotlin.gradle.plugin.mpp.apple.XCFramework

kotlin {
    val xcf = XCFramework("Shared")
    listOf(iosArm64(), iosSimulatorArm64()).forEach { target ->
        target.binaries.framework {
            baseName = "Shared"
            isStatic = true
            xcf.add(this)
        }
    }
}
```

- Tasks: `linkDebugFrameworkIosArm64` and `assembleSharedReleaseXCFramework`. Every slice needs the same `baseName`.
- `export(project(":dependency"))` works only for `api` dependencies. It disables dead-code elimination for them, so the binary grows. Avoid `transitiveExport`; list what consumers need.
- Direct integration uses `embedAndSignAppleFrameworkForXcode`, which exists only when `binaries.framework` is declared. Put the script phase before Compile Sources, clear "Based on dependency analysis", and turn off User Script Sandboxing. If you built with sandboxing on, run `./gradlew --stop` afterwards.
- A custom Xcode configuration needs the user-defined setting `KOTLIN_FRAMEWORK_BUILD_TYPE` set to `Debug` or `Release`.
- Direct integration does not fit a KMP module that has CocoaPods dependencies.

## Importing native libraries

- Pure Swift modules cannot be imported. Expose an `@objc` API, or declare a Kotlin interface and have Swift implement and inject it.
- In `.def` files, `headerFilter` limits what is bound and `excludeFilter` overrides it. `foreignExceptionMode=objc-wrap` turns Objective-C exceptions into `ForeignException` instead of crashing. `disableDesignatedInitializerChecks` relaxes initializer errors, `userSetupHint` adds text to consumers' linker errors, and `staticLibraries` is experimental. [Full list](https://kotlinlang.org/docs/native-definition-file.html).
- To use one cinterop from a shared source set such as `appleMain`, set `kotlin.mpp.enableCInteropCommonization=true`. Hiding the warning does not enable it.
- Published klibs must not contain absolute local header or library paths.
- **Crash at launch on an older OS:** naming an Objective-C class in Kotlin links it strongly. If the class is missing on that OS, the app dies at launch even when a runtime check guards the code. Put the class behind a Swift or Objective-C wrapper with the availability check there.
- Native dependencies of a klib always behave as `api`: bindings leak to consumers. Configure the library yourself under a unique package instead of relying on a transitive binding, and keep native types out of your public Kotlin API.
- Broken klib links surface at runtime by default. Compile with `-Xpartial-linkage-loglevel=ERROR` to fail the build instead. More in [import stability](https://kotlinlang.org/docs/native-lib-import-stability.html).

## Memory

- A retain cycle that crosses Kotlin and Objective-C objects is never collected. Break it with `weak` or `unowned` in Swift.
- Swift objects passed to Kotlin are released only after a Kotlin GC. `deinit` can run late, and on a GC thread if the object did not cross on the main thread.
- A long Kotlin loop that creates Objective-C temporaries needs `autoreleasepool` inside the loop.
- `StableRef` must be disposed exactly once, after the last callback. `staticCFunction` lambdas cannot capture.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate Apple artifact, cinterop, export, and lifetime configuration before building consumer proof. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

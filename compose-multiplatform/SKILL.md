---
name: compose-multiplatform
description: "Shared Compose UI. Use for Android/iOS/desktop/web setup, state, lifecycle, navigation, resources, native views, accessibility, tests, previews or packaging. Not for non-UI KMP or SwiftUI-only apps."
compatibility: "Compose Multiplatform 1.13.0; Android minSdk 24 and compileSdk 37.1, iOS 14+, macOS 13 arm64, Windows 10/Ubuntu 20.04 x86-64 or arm64, WasmGC browsers. Kotlin 2.4.0+ for Native, 2.4.20+ for JS/Wasm; Compose compiler matches Kotlin/KMP. Desktop JDK 11+; native packaging JDK 17+. Python 3.11+ helper."
metadata:
  category: "android-compose"
  author: "Philipp Grosswiler"
  tags: "compose-ui"
  source: "https://kotlinlang.org/docs/multiplatform/compose-multiplatform.html"
  sourceVersion: "Compose Multiplatform v1.13.0@194f46f6e01532c2508ac4c48ce15ea421997dee; Kotlin v2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T18:15:26+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:46+01:00"
---

# Compose Multiplatform

## Purpose

Build, migrate, test and ship shared Compose UI. Use `kotlin-multiplatform` for targets and hierarchy, `kotlin-gradle` for toolchains, `kotlin-native-apple-interop` for the iOS framework, and `xtool` for iOS deployment without Xcode.

## Prerequisites

- `org.jetbrains.kotlin.plugin.compose` must have exactly the Kotlin version. `org.jetbrains.compose` is versioned separately. Apply both in every module that uses Compose.
- Compose 1.13.0 needs Kotlin 2.4.0+ for Native and 2.4.20+ for JS and Wasm. Compose 1.8+ needs Kotlin 2.1+ with K2.
- iOS builds need macOS with Xcode. Desktop apps run on JDK 11+, but native packaging needs JDK 17+.

Platform floors for 1.13.0: Android API 24 with compileSdk 37.1, iOS 14, macOS 13 arm64, Windows 10 and Ubuntu 20.04 (x86-64 or arm64), and WasmGC browsers. The [compatibility page](https://kotlinlang.org/docs/multiplatform/compose-compatibility-and-versioning.html) still says API 21 for Android; the [1.13.0 release notes](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.13.0) are right. Set the minor SDK with `compileSdk { version = release(37) { minorApiLevel = 1 } }`.

## Limitations

Previews and Hot Reload run on the JVM only. A desktop or common semantics test says nothing about iOS touch and VoiceOver, Android instrumentation or browser behaviour. Fonts, scrolling and text rendering differ by platform on purpose, so keep screenshot baselines per platform.

## Dependencies

Accessors such as `compose.runtime`, `compose.material3`, `compose.components.resources`, `compose.uiTest` and `compose.desktop.currentOs` are deprecated since 1.12. Use coordinates:

```kotlin
commonMain.dependencies {
    implementation("org.jetbrains.compose.runtime:runtime:1.13.0")
    implementation("org.jetbrains.compose.foundation:foundation:1.13.0")
    implementation("org.jetbrains.compose.material3:material3:1.13.0")
    implementation("org.jetbrains.compose.components:components-resources:1.13.0")
}
commonTest.dependencies {
    implementation("org.jetbrains.compose.ui:ui-test:1.13.0")
}
```

Other libraries have their own versions. For 1.13.0, under `org.jetbrains.androidx`: lifecycle 2.11.0, navigation 2.10.0, navigation3 1.2.0 and savedstate 1.4.0. Material3 Adaptive is `org.jetbrains.compose.material3.adaptive:…:1.4.0-alpha01`. Take these from the component table in each release's notes. Use the `org.jetbrains.*` group in common code, not `androidx.*`.

## Upgrading to 1.13.0

- `compose.web.targets(...)` is deleted. Configure web targets in the Kotlin Multiplatform DSL.
- Skottie is no longer bundled. Add `org.jetbrains.skiko:skiko-skottie` to `commonMain`, and on desktop `org.jetbrains.skiko:skiko-skottie-awt-runtime-all`.
- Desktop packages drop the JRE fonts. Restore them with `stripJreFonts = false` in `nativeDistributions`, and check text in the packaged app.
- `AlignedToScreen` is now `AlignedToScreenAvailableBounds` and `CenteredOnScreen` is `CenteredInScreenBounds`, which now ignores insets.
- Libraries that use the experimental `DragAndDropTransferAction` must be recompiled.
- iOS text now follows the Dynamic Type setting, so recheck layouts at large sizes.
- `ComposeUiFlags.useLegacyRenderNodeLayers` is removed.
- `compose { dependencyCompatibility { } }` can exclude a library from the dependency check.

Avoid `disableNativeCache` except as the documented workaround for older libraries; it slows every native build.

## Resources

- Put files in `<sourceSet>/composeResources/{drawable,font,values,files}`. Every qualified resource also needs an unqualified default, or lookup fails at runtime on other locales or densities.
- Resources outside `commonMain` or in several modules need Compose 1.6.10+, Kotlin 2.0+ and Gradle 7.6+.
- With `com.android.kotlin.multiplatform.library`, set `androidResources.enable = true` (AGP 8.8+), or Android builds lack the resources.
- Web loads resources asynchronously, so a first frame can be empty. In tests, 1.13.0 adds `awaitPendingResourceStateLoads()`.
- Pass large media by `Res.getUri()` rather than reading the bytes.

## Lifecycle, ViewModel and navigation

- On web, the lifecycle skips `CREATED` and normally never reaches `DESTROYED`. Do not put required cleanup there.
- Desktop needs `kotlinx-coroutines-swing`, or `viewModelScope` and lifecycle collection fail because `Dispatchers.Main.immediate` is missing.
- In common code, call `viewModel { MyViewModel(...) }` with an initializer. Without one it works on JVM and fails elsewhere, because other targets have no reflection.
- Navigation 3 keeps `rememberSaveable` state and ViewModels per entry only if you add the matching entry decorators.
- Default back input differs: Android gesture or button, iOS edge swipe, desktop Esc. A custom transition can replace the platform's own.

Example: a checkout form shared by an iOS shell and a desktop window. Leave and reopen the draft on both and expect it restored, then check focus and back or close in each shell. A common test of field validation covers neither.

## Tests

- Common tests use `runComposeUiTest { }`, not a JUnit `TestRule`.
- Desktop tests also need the runtime `org.jetbrains.compose.desktop:desktop-jvm-<os>-<arch>:<version>`.
- Android device tests need a configured device source set and the UI test manifest artifact.

## Web and desktop packaging

- `composeCompatibilityBrowserDistribution` builds Wasm with a JS fallback for browsers without WasmGC. Both targets must be configured.
- 1.13.0 supports AppCDS and AOT caches for faster desktop startup ([PR](https://github.com/JetBrains/compose-multiplatform/pull/5644)).

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Inventory Compose plugin wiring, entry points, resources, tests, and packaging before changing them. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

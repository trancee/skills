# Setup, compatibility, and targets

Sources: [compatibility and versions](https://kotlinlang.org/docs/multiplatform/compose-compatibility-and-versioning.html) and [Compose compiler migration](https://kotlinlang.org/docs/multiplatform/compose-compiler.html).

Version owners:
- `org.jetbrains.compose`: Compose Multiplatform release (current 1.13.0)
- `org.jetbrains.kotlin.multiplatform`: Kotlin/KMP release
- `org.jetbrains.kotlin.plugin.compose`: exactly the Kotlin/KMP version

Compose 1.12 deprecates `compose.runtime`, `compose.foundation`, `compose.material3`, `compose.components.resources`, `compose.uiTest`, and similar dependency accessors. Declare the direct coordinates/versions from the release component table; Material3, lifecycle, and navigation versions can differ from the Compose plugin.

Current direct examples:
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
Refresh every coordinate from the same release table during upgrades; do not derive Material3/lifecycle/navigation versions from the Compose plugin version.

Apply both Compose plugins to every module that uses Compose. Since Compose 1.6.10/Kotlin 2.0, use the Kotlin Compose compiler Gradle plugin and `composeCompiler {}` options; remove legacy compiler artifact coordinates/options.

Compose 1.13.0 supported floors:
- Android 7/API 24; `compileSdk { version = release(37) { minorApiLevel = 1 } }`
- iOS 14
- macOS 13 arm64
- Windows 10 x86-64/arm64
- Ubuntu 20.04 x86-64/arm64
- browsers with WasmGC

The 1.13.0 release specifies Kotlin 2.4.0+ for Native and 2.4.20+ for JS/Wasm. Kotlin/KMP 2.5.0 fully supports Gradle 8.14–9.8.1, AGP 8.8.2–9.4.1, and Xcode 27.0 per the [KMP compatibility table](https://kotlinlang.org/docs/multiplatform/multiplatform-compatibility-guide.html). Keep compatible existing pins and also check AGP's support for compileSdk 37.1 before updating the Android tuple.

Every target needs a platform entry point:
- Android: `ComponentActivity`/`setContent`
- iOS: `ComposeUIViewController` exported to Swift/SwiftUI/UIKit shell
- desktop JVM: `application`/`Window` or `singleWindowApplication`
- web JS/Wasm: target `main` attaching Compose to the page/viewport

Desktop runtime requires JDK 11+, and `jpackage` native distribution requires JDK 17+. Hot Reload is JVM-only. iOS requires macOS/Xcode for final build/run. Web compatibility mode emits JS+Wasm via `composeCompatibilityBrowserDistribution`.

Compose Android uses Google-published Jetpack artifacts selected by the Compose Multiplatform release. The generic compatibility page still lists API 21 for Android; the [1.13.0 release notes](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.13.0) and resolved Android artifacts take precedence. Do not force every AndroidX artifact to the Compose plugin version; use the release component table.

For [1.13.0 migration](https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.13.0), remove deleted `compose.web.targets(...)` and configure web targets in the KMP DSL. Skottie is no longer bundled; if needed, add `org.jetbrains.skiko:skiko-skottie` to `commonMain` and `org.jetbrains.skiko:skiko-skottie-awt-runtime-all` to `desktopMain`. Desktop distributions now strip JRE fonts by default; set `stripJreFonts = false` in `nativeDistributions` only when needed and test the packaged app. Use the same release's component table for Material3 Adaptive, lifecycle, navigation, and saved state.

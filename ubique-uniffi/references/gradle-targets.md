# Gradle targets, packaging, and migration

Use the version contract in `versions-generation.md` through the core procedure. This reference covers OxiKT 1.5.0, not Gobley's separate plugin/variant/classifier DSL.

## Module configuration

Apply `kotlin("multiplatform")` and `dev.oxikt.gradle.plugin` in the owning module. Provide Maven Central in plugin management and dependency resolution. Set `cargo.packageDirectory` to the directory containing Cargo.toml when it differs from the module root.

Choose one generation mode:

```kotlin
uniffi {
    generateFromLibrary {
        packageName = "example.core"
    }
}
```

Library mode builds a host library and extracts its UniFFI metadata; it works with proc macros and UDL scaffolding. Pure UDL mode can instead use `generateFromUdl { udlFile = layout.projectDirectory.file("src/core.udl") }`, without building the host library for generation. Keep the Rust build-script/include scaffolding and use library mode for metadata spanning proc macros or multiple crates.

`packageName` overrides root TOML `package_name` for the selected crate since 1.3.0. Replace the old, ineffective `namespace` setting; do not combine conflicting package owners. The plugin adds the matching shared runtime and generated-code dependencies unless explicitly disabled.

`generateFromLibrary { metadataNoDeps = true }` is available since 1.5.0. Enable it only when every required UniFFI type comes from a workspace member; verify external-type generation before removing dependency metadata.

Sources: [getting started](https://docs.oxikt.dev/guide/getting-started/), [generation modes](https://docs.oxikt.dev/guide/proc-macros-vs-udl/), [Gradle DSL](https://docs.oxikt.dev/guide/configuration/gradle-dsl/).

## Target matrix and release scope

| Kotlin target | Rust target / selection | Artifact delivery |
| --- | --- | --- |
| `jvm()` | host in debug; desktop matrix in release | dynamic library in JVM resources, JNA |
| `android { }` | selected debug ABIs; three supported release ABIs | dynamic library in AGP jniLibs, JNA |
| `iosArm64()` | `aarch64-apple-ios` | static library/cinterop |
| `iosSimulatorArm64()` | `aarch64-apple-ios-sim` | static library/cinterop |
| `iosX64()` | `x86_64-apple-ios` | static library/cinterop |
| `macosArm64()` | `aarch64-apple-darwin` | static library/cinterop |
| `linuxX64()` / `linuxArm64()` | corresponding Linux GNU triple | static library/cinterop |
| `mingwX64()` | `x86_64-pc-windows-gnu` | static library/cinterop |

Unsupported targets fail with `Unhandled target`; no JS/Wasm stubs are promised. Native `macosX64` was removed in 1.1.0, while Intel macOS JVM libraries remain part of the release matrix. Apple builds require a capable macOS/Xcode host; guard target declarations using `dev.oxikt.gradle.plugin.model.RustHost.Platform.MacOS.isCurrent` when the script also runs elsewhere.

Default builds use Cargo dev profile. `-PreleaseBuild=true` enables optimized Cargo builds **and expands target selection**: JVM includes arm64/x64 macOS and Linux plus x64 Windows; Android includes arm64-v8a, armeabi-v7a, and x86_64. A debug JVM artifact is host-specific, not restricted to the literal machine that built it. Release JVM builds require all selected cross C toolchains/linkers.

JVM binaries are copied into resources under JNA platform prefixes, e.g. `linux-x86-64/libcore.so`. Verify both the crate library and the shared runtime's native library on the runtime classpath. Do not import Gobley's separate runtime-JAR classifier recipe or `embedRustLibrary` controls. The diagnostic `uniffi.component.<namespace>.libraryOverride` must not hide an incomplete published artifact.

Source: [targets](https://docs.oxikt.dev/guide/targets/).

## Android and host tests

Since 1.1.0, use AGP 9's Android-KMP library plugin, not `com.android.library` / `androidTarget()`:

```kotlin
plugins {
    kotlin("multiplatform") // consumer version owner
    id("com.android.kotlin.multiplatform.library") version "9.3.1"
    id("dev.oxikt.gradle.plugin") version "1.5.0"
}
kotlin {
    android {
        namespace = "example.core"
        compileSdk = 37
        minSdk = 21
        withHostTest {}
    }
}
cargo {
    ndkVersion = "28.1.13356709"
    androidDebugAbis.add("arm64-v8a")
}
```

The released runtime is built with compileSdk 37 and minSdk 21. Validate the consumer's resolved AAR metadata and SDK policy; the NDK version above is an example pin. NDK selection is explicit pin, otherwise newest under ANDROID_HOME/ndk, falling back to ANDROID_NDK_ROOT. Debug ABI precedence is DSL selection, then `-PandroidAbis=...`, then host defaults; supported values are arm64-v8a, armeabi-v7a, and x86_64. This does not narrow release ABIs.

Android host tests run on a desktop JVM. OxiKT 1.5.0 puts the crate's host library on the test classpath, not in test resources (AGP drops `.so` files). Use `uniffiAndroidHostTestLibraries` for each Rust-bound dependency needed by `androidMain` only or when no `jvm()` target supplies it. With runtime auto-insertion disabled, add matching `dev.oxikt:runtime-jvm` where needed. These tests are not device/ABI proof. Inspect final minified app, consumer R8 rules, and native dependencies including applicable [16 KB ELF/ZIP alignment](https://developer.android.com/guide/practices/page-sizes).

## Native commonization and linker failures

Set `kotlin.mpp.enableCInteropCommonization=true` in gradle.properties for any Native target. Generated code lives in shared nativeMain; the plugin creates `uniffi-cinterop` and target .def files. Keep runtime/crate `common.h` identities aligned rather than manually copying or renaming shared FFI types.

1.3.0 fixes duplicated Native RustBuffer identity (`IrClassSymbolImpl is already bound`) and moves primitive converters/cleaner into the runtime. 1.3.1 feeds a repository-provided runtime cinterop KLIB into shared-source commonization, fixing unresolved FFI references in `compileNativeMainKotlinMetadata`. These are header/runtime identity problems, **not** old-LLVM linker problems.

For actual unknown-relocation/object-format failures from a proven Kotlin/Native/Rust LLVM mismatch:

```kotlin
import dev.oxikt.gradle.plugin.extensions.useRustUpLinker
kotlin {
    mingwX64 {
        compilations.getByName("test") { useRustUpLinker() }
    }
}
```

The helper requires the active Rustup toolchain's linker. It does not replace missing Apple SDKs or fix a wrong deployment minimum. Align Rust, dependent C/C++ objects, Kotlin framework, and app deployment floors; keep device/simulator architectures distinct.

Sources: [1.3.1 release](https://github.com/UbiqueInnovation/oxikt/releases/tag/v1.3.1), [shared headers](https://docs.oxikt.dev/internals/bindgen/#headers), [Gradle DSL](https://docs.oxikt.dev/guide/configuration/gradle-dsl/).

## Build reuse and diagnostics

Discover actual module tasks with `tasks --all`. Kotlin compile tasks depend on binding/native producers; task families include installBindgen, buildBindings, buildLibraryForBindings, cargoBuild<RustTarget><Debug|Release>, mergeUniffiJvmResources, and mergeUniffiAndroidJniLibs. Update direct references to `mergeUniffiAndroidHostTestResources` to `mergeUniffiAndroidHostTestLibraries` for 1.5.0. IDE sync uses dummy Native cinterop definitions, not verified cross-target binaries.

`cargo.targetDirectory` or CARGO_TARGET_DIR can share Cargo artifacts across Gradle builds; keep Gradle output directories separate. The Cargo directory survives Gradle clean. Configure `rustcWrapper`/`rustcWorkspaceWrapper` for an existing sccache policy, or `compilations.linuxX64 { useCross = true }` for a provisioned cross environment. Configuration-time metadata is no-deps; bindgen's full type resolution has different requirements.

`cargo { features }` enables features for every build; `cargo { compilations.<target> { features } }` selects them for one Rust target. Keep API-affecting features aligned between generation and delivered binaries. OxiKT defaults to workspace mode: declare required `crate-type` entries on each crate and declare the plugin in a multi-module root with `apply false`. Choose `cargo { buildMode = BuildMode.Individual }` only when the build should operate per crate, then inspect the resulting Cargo feature resolution.

Cargo owns Rust freshness detection: it is invoked on every build, while downstream tasks remain up to date if artifacts do not change. Since 1.3.3, `buildBindings` tracks only `uniffi.toml` next to the library or UDL rather than the whole crate directory, avoiding task-output input cycles when Gradle lives inside the crate.

For externally built artifacts, `cargo { prebuiltLibraries }` selects a directory laid out like Cargo's target directory instead of building the libraries. Match the selected targets, profiles, features, and runtime ABI to those artifacts. Kotlin/Native reads linker options from a `.native-static-libs` file next to each static library; deliver those sidecars with the libraries. This supports parallel CI producers but does not itself prove packaging or execution.

Sources: [prebuilt release contract](https://github.com/UbiqueInnovation/oxikt/releases/tag/v1.3.5), [current Gradle DSL and build modes](https://docs.oxikt.dev/guide/configuration/gradle-dsl/).

For stale binaries, correct the input/source/runtime mismatch, then clean only owned outputs. Do not wipe global caches or disable checksum checks. `formatCode=true` invokes external ktlint; unresolved formatting warnings are not a successful lint gate.

## Migration and failure routing

- Legacy Trixnity -> v0.7.0 was the last legacy-style branch; current Ubique uses one rewritten plugin. Do not infer chronology from old version numbers; remove obsolete plugin IDs and migrate their callers/configuration together.
- Ubique 1.0.x -> migrate Android plugin/source sets to AGP 9, remove unsupported Native macosX64, and replace injected datetime assumptions with the current Kotlin time APIs.
- 1.1.x -> 1.2.0 changes UniFFI from 0.28 to 0.32, including NoPointer -> NoHandle, borrowed-byte support, and callback vtable changes. Regenerate and rebuild every participating module.
- 1.3.x -> use packageName, remove ignored import_pointer_from/disable_java_cleaner settings, and use the matching tagged generator/runtime. For older generators configured from a moving branch, explicitly pin a supported tag or revision.
- Missing target/NDK -> provision the real standard library/compiler/linker; the plugin retries a missing Rust target with Rustup, but Rustup target installation does not install cross C linkers.
- Load failure -> check platform resources, native transitive dependencies, process architecture, and debug/release matrix before using overrides.
- spmForKmp conflict -> 1.5.0 updates the upstream pin to 1.9.7; check the supported Swift/Kotlin tuple before altering OxiKT's cinterop identity.

Sources: [tagged release notes](https://github.com/UbiqueInnovation/oxikt/releases/tag/v1.5.0), [troubleshooting](https://docs.oxikt.dev/guide/troubleshooting/), [build performance](https://docs.oxikt.dev/guide/configuration/build-performance/).

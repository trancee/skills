---
name: gobley
description: "Use for Gobley Cargo/UniFFI plugins, Rust-to-KMP bindings, types and lifetimes, or Android/JVM/Native packaging and linking. Don't use for OxiKT, Swift/Python bindings, or JS/Wasm UniFFI."
compatibility: "Baseline: Gobley 0.3.7 with UniFFI 0.29.4. Requires Cargo/Rust, a compatible Kotlin/Gradle/JDK tuple, Android SDK/NDK for Android, and macOS/Xcode for Apple builds. Inspector requires Python 3.11+. JS/Wasm UniFFI implementations are stubs, not working Rust interop."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "native-interop"
  source: "https://github.com/gobley/gobley"
  sourceVersion: "Gobley v0.3.7@0309dc04fd8dbf89eb3cf9cd796c746b1979cce2; UniFFI 0.29.4; documentation checked 2026-10-08"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-08T13:13:46+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:08:12+01:00"
---

# Gobley

## Purpose

Integrate a Rust library into Kotlin Multiplatform with Gobley, from binding generation and ownership to packaging and consumers.

## Prerequisites

Cargo/Rust and a compatible Kotlin/Gradle/JDK set; Android needs the SDK and NDK, and Apple builds need macOS and Xcode. Use Gobley 0.3.7 with UniFFI 0.29.4 unless you verified another pair with [release and setup guidance](references/versions-setup.md). The live documentation also describes unpublished versions.

## Limitations

UniFFI bindings work on Android, JVM and Kotlin/Native. JS and Wasm get stubs that throw `NotImplementedError`; embedding a Cargo WASM file does not change that. Use `ubique-uniffi` for OxiKT and `kotlin-native-apple-interop` for exporting Kotlin frameworks to Swift.

## Prepare the Rust crate

- Android and JVM need the crate type `cdylib`; Kotlin/Native needs `staticlib`. Request only the kinds you use.
- Pin UniFFI exactly (`=0.29.4`) and check the resolved version in `Cargo.lock`.
- Use the library target name that Cargo reports. Do not derive it from the package name.
- Proc macros: call `uniffi::setup_scaffolding!()` once at the crate root. With UDL, keep the build-script scaffolding instead and do not add the macro.
- Templates for a new crate: `assets/Cargo.toml` and `assets/lib.rs`. Keep the sources and features of an existing crate.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; the inspector uses offline Cargo metadata, not a build. Match `--require-kind` to the intended targets and `--uniffi-version` to the selected bindgen.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-cargo.py` | Check an Android/JVM plus Native crate and fail on manifest warnings. | `python3 scripts/inspect-cargo.py --manifest path/to/Cargo.toml --require-kind cdylib --require-kind staticlib --uniffi-version 0.29.4 --strict --json` |

## Configure Gradle

Read [versions and setup](references/versions-setup.md), then [Gradle and packaging](references/gradle-packaging.md).

- Add Maven Central to **plugin management** as well as to the dependency repositories.
- Apply `dev.gobley.cargo` and `dev.gobley.uniffi` in the same version, plus the Kotlin **atomicfu** compiler plugin in the Kotlin version.
- Set `cargo.packageDirectory` if the crate is outside the Gradle module.
- Configure exactly one of `generateFromLibrary` and `generateFromUdl`. Library mode is the default.
- Change Rust, UDL or configuration, never the generated Kotlin. Gobley owns generated source directories, dependencies, cinterop and link tasks.
- Consumer modules, including those with Android local unit tests, also need `dev.gobley.rust`.
- An IDE sync can build Rust code.

## Design the API

Read [bindings and ownership](references/bindings-api.md) for records, errors, objects, custom types, serialization and async.

- Values are serialized at each call, so export coarse operations.
- Return expected failures as exported error types. Keep panics separate.
- Each generated object needs an owner that calls `close()`, also after an exception. This releases one reference; the Rust object lives until the last `Arc` is gone.
- Keep checksum checks on. Fix a mismatch by rebuilding with the same crate, version and features, not with `omitChecksums`.

## Package and publish

- **Android:** check the ABIs, the dependent `.so` files, the generated JNA keep rules and 16 KB alignment. Test a minified release on a device or emulator.
- **JVM:** select the shipped targets with `embedRustLibrary`. A host-only filter is for local tests. Match the architecture of the running JVM.
- **Native:** set the same deployment target for Rust, C/C++, the framework and the app.
- **Publishing:** set `jvmPublishingVariant` and `nativeVariant`. Publish the native runtime artifacts too, and test a separate consumer that uses only the repository.

Compiling Kotlin does not prove that the library loads. Make a real generated call on every target you claim, including a typed error and `close()`. List targets that you could not run as unverified.

## Examples

For a new host-JVM project, copy `assets/Cargo.toml`, `assets/settings.gradle.kts`, and `assets/build.gradle.kts` to the project root, `assets/lib.rs` to `src/lib.rs`, and `assets/Smoke.kt` to `src/jvmMain/kotlin/Smoke.kt`. Its pinned versions are no reason to downgrade an existing project.

```bash
./gradlew interopSmoke
```

It checks an addition, a typed overflow error, a Unicode `Greeter` call and `close()` on the host only.

## Troubleshooting

- Plugin not found: `mavenCentral()` is missing in `pluginManagement`.
- Crate not found in the library: check the selected crate and binary, the scaffolding, the generation mode and the exact UniFFI version.
- Native library does not load: first separate a missing file, classifier or ABI from missing exports or JNA keep rules by inspecting the packaged artifact.
- Local unit tests fail to load it: they run on the desktop JVM and cannot use the Android `.so` files. Add the host JVM runtime and the Rust plugin.
- Linker, deployment target or page size errors: read [platform troubleshooting](references/platform-troubleshooting.md).

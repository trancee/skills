---
name: ubique-uniffi
description: "Use for OxiKT/Ubique UniFFI Gradle, runtime and bindgen, shared Rust objects on Android/JVM/Native, or legacy Ubique/Trixnity migration. Don't use for Gobley, Swift/Python bindings, or JS/Wasm."
compatibility: "OxiKT 1.5.0 requires UniFFI exactly 0.32.0; Rust >=1.91, Gradle >=9.6.1, Kotlin >=2.4.0, JDK >=17. Android requires AGP 9 Android-KMP plugin and NDK; Apple execution requires macOS/Xcode. Native requires cinterop commonization. Lockfile helper requires Python 3.11+. Keep Gradle within the selected KGP's validated range."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "native-interop"
  source: "https://github.com/UbiqueInnovation/oxikt"
  sourceVersion: "OxiKT v1.5.0@a98174816d5cd3b71f89c5c87b140e1887563387; UniFFI 0.32.0; Kotlin example pin 2.4.21"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-08T13:30:08+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:08:12+01:00"
---

# OxiKT (Ubique UniFFI)

## Purpose

Generate, package and verify Rust bindings for Kotlin Multiplatform with OxiKT, including objects shared between modules. Migrate older `ch.ubique.uniffi` or Trixnity integrations.

## Prerequisites

OxiKT 1.5.0 needs UniFFI **exactly** 0.32.0, Rust 1.91+, Gradle 9.6.1+ (within the range your Kotlin Gradle plugin supports), Kotlin 2.4.0+ and JDK 17+. Android needs the AGP 9 Android-KMP plugin and the NDK. Apple targets need macOS and Xcode.

## Limitations

Supported targets are Android, JVM and Native; JS and Wasm do not work. Native has no runtime version checks. Use `gobley` for Gobley projects and `kotlin-native-apple-interop` for exporting frameworks to Swift. Do not mix the forks in one integration.

## Versions

Read [versions, migration and manual generation](references/versions-generation.md). The plugin, the shared runtime and the generator must have the same OxiKT version in all modules. UniFFI has its own exact pin. Since 1.4.0 the coordinates are `dev.oxikt`; older ones are `ch.ubique.uniffi`.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Repeat `--lock` for independent workspaces and set `--expected` from the selected OxiKT release. The checker reads resolved versions without running Cargo.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/check-uniffi-lock.py` | Check one workspace for the exact UniFFI version required by OxiKT 1.5.0. | `python3 scripts/check-uniffi-lock.py --lock path/to/Cargo.lock --expected 0.32.0 --json` |

## Safety rules

Checksums do not detect violations of these rules, and a violation can corrupt memory or abort the process:

- Every crate and dependency must use Rust's **default allocator**, because one crate frees buffers that another allocated. Search for `#[global_allocator]` in sources and enabled features; the lockfile does not show it.
- All modules must use the same source, version and features of a shared crate.
- Do not pass a Kotlin implementation of a foreign trait from its defining crate to functions of another crate. The process aborts, and no exception handler can catch it.

## Configure Gradle

Read [Gradle targets and packaging](references/gradle-targets.md).

- Apply KMP and the single plugin `dev.oxikt.gradle.plugin`. Do not add Gobley's Cargo, Rust and UniFFI plugins or its atomicfu requirement.
- Configure one of `generateFromLibrary()` and `generateFromUdl { udlFile = ... }`. There is no default.
- Crate types: `lib` for Rust dependents, `cdylib` for JVM and Android, `staticlib` for Native.
- Proc macros need one `uniffi::setup_scaffolding!()`. UDL crates keep their own scaffolding and must not add it.
- Set the package with `packageName` in Gradle or `package_name` at the root of `uniffi.toml`. Gradle wins for its own crate.
- Any Native target needs `kotlin.mpp.enableCInteropCommonization=true` in `gradle.properties`.
- Android uses `com.android.kotlin.multiplatform.library` with `kotlin { android { } }`, not `androidTarget()`.
- `-PreleaseBuild=true` also **adds targets**: all desktop platforms for JVM and all Android ABIs. Install the cross toolchains first.

## Design the API and share types

Read [runtime, ownership and modules](references/runtime-api.md).

- Give each object an owner that calls `close()` or `use {}`. The cleaner is only a fallback.
- Use one Gradle module and one unique Kotlin package per crate, with matching Cargo and Kotlin dependencies. Use `api` if shared types are public.
- Keep `generateBindingsForExternalCrates=false` for your own crates, or shared types are generated twice. Enable it only for a third-party crate without a Kotlin module.
- Keep the API checksums on.

## Examples

For a new host-JVM project, copy `assets/Cargo.toml`, `assets/settings.gradle.kts`, and `assets/build.gradle.kts` to the project root, `assets/lib.rs` to `src/lib.rs`, and `assets/Smoke.kt` to `src/jvmMain/kotlin/Smoke.kt`. Use its Java 21 toolchain and a compatible wrapper.

```bash
./gradlew interopSmoke
```

It checks integer and error results, a Unicode round trip and object destruction on the host only. Generating or compiling bindings does not prove that the crate and the shared runtime library load; make a real call on every target you claim, and list the rest as unverified.

## Troubleshooting

- Contract or API mismatch: align UniFFI, generator, runtime, plugin and the loaded crate, then rebuild. Do not disable checks.
- Crash during a buffer transfer: check the allocator and the shared-crate versions first.
- Duplicate Kotlin types: a crate has two owning modules, or external-crate generation is on.
- `IrClassSymbolImpl is already bound` or unresolved cinterop on Native: check commonization and that runtime and generator are at least 1.3.1.
- Missing native library, ABI, NDK or linker: read [Gradle targets and packaging](references/gradle-targets.md).

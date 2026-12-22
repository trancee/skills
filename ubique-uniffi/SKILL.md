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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# OxiKT (Ubique UniFFI)

## Purpose

Generate, package, and verify Rust bindings for Kotlin Multiplatform with OxiKT, including runtime identity and ownership across modules. Migrate legacy `ch.ubique.uniffi` or Trixnity integrations as one coordinated version change.

## Prerequisites

OxiKT 1.5.0 requires UniFFI exactly 0.32.0, Rust ≥1.91, Gradle ≥9.6.1 within the selected KGP's validated range, Kotlin ≥2.4.0, and JDK ≥17. Android needs AGP 9's Android-KMP plugin and NDK; Apple execution needs macOS/Xcode. Native needs cinterop commonization. The lockfile helper needs Python 3.11+.

## Limitations

Use only supported Android, JVM, and Native targets on capable hosts; JS/Wasm is not working interop. Native lacks the runtime checks available on JVM/Android. Keep one fork per integration: route Gobley to `gobley` and framework-to-Swift export to `kotlin-native-apple-interop`.

## Step 1: Select the fork and version contract

1. Record owning Gradle modules, Cargo packages/workspace, Rust library names, Kotlin packages, shared types, target/host matrix, release/publication scope, and installed toolchain tuple.
2. Read `references/versions-generation.md`. Pin the **OxiKT** plugin, shared runtime, and generator together; pin UniFFI separately to the exact supported version. Use the migration branch for existing `ch.ubique.uniffi` builds.
3. Route general toolchain/hierarchy work to `kotlin-gradle` / `kotlin-multiplatform`; specify only shipped targets in the build.

Gate: fork, module/crate ownership, exact version tuple, and executable target matrix are explicit.

## Step 2: Establish runtime and Rust safety invariants

1. Read `references/runtime-api.md` before sharing objects, buffers, callbacks, or types across modules.
2. Use Rust's default allocator throughout the participating crates and dependencies so a receiving crate can free buffers allocated by the shared runtime. Inspect sources and enabled features for `#[global_allocator]` overrides; use the lockfile only to identify resolved dependencies.
3. Resolve Cargo dependencies and run the [lockfile checker](#available-scripts) for each relevant workspace.
4. Treat checker output as resolved-version evidence only; also verify actual loaded binaries, plugin/runtime/generator revision, and shared-crate versions.
5. New crate -> copy `assets/Cargo.toml` and `assets/lib.rs` to the owning module, placing Rust at `src/lib.rs`. Use `lib` for Rust dependents, `cdylib` for JVM/Android, and `staticlib` for Native. Existing crate -> preserve feature/source ownership.

Gate: version graph and default-allocator/shared-crate invariants hold before crossing the FFI.

## Step 3: Configure and generate one module

1. Read `references/gradle-targets.md`.
2. Apply KMP plus the unified `dev.oxikt.gradle.plugin`; configure Maven Central for plugin and dependency resolution. Do not add Gobley's separate Cargo/Rust/UniFFI plugins or compiler-plugin assumptions.
3. Set `cargo.packageDirectory` only when the manifest is outside the Gradle module. Select one `generateFromLibrary()` or `generateFromUdl { udlFile = ... }`; neither is implicit.
4. Proc macros -> export the API and call `uniffi::setup_scaffolding!()` once. UDL -> retain generated/include scaffolding; do not add a second setup macro to the same crate.
5. Set package ownership with `packageName` in the generation block or root-level `package_name` in `uniffi.toml`; Gradle takes precedence for the owning crate.
6. Keep automatic runtime/dependencies unless all replacements are explicitly owned. Runtime version must match the generator/plugin across modules.
7. Any Native target -> set `kotlin.mpp.enableCInteropCommonization=true`. Use the 1.3.1 published-runtime commonizer fix rather than cloning the runtime into the app or suppressing Native diagnostics.
8. New host-JVM proof -> use the [bundled example](#examples). Existing project -> merge required configuration only.

Gate: Gradle generates current bindings and compiles them against the intended shared runtime.

## Step 4: Expose APIs and compose modules

1. Read `references/runtime-api.md` for records/errors/objects, borrowed bytes, callbacks, async, custom types, and serialization.
2. Give each generated Rust object a lifetime owner; release with `close()`/`destroy()`/scoped use. Test calls after close and exception paths; cleaner timing is not resource-lifetime control.
3. Multi-module -> assign one Gradle module per Cargo crate, a unique Kotlin package per crate, and matching Cargo plus Kotlin project dependencies. Use `api` when shared types cross the public API.
4. Keep `generateBindingsForExternalCrates=false` for owned multi-module crates; enabling it duplicates shared Kotlin types. Enable only for a third-party UniFFI crate without its own Kotlin module.
5. Build all modules against the same shared-crate version. Do not pass a Kotlin foreign-trait implementation from its defining crate into another crate's functions on the documented unsupported path; it can abort the process.
6. Map expected Rust failures to typed exported errors; keep panics distinct. Retain JVM/Android API checksums and the independent contract-version check; neither detects every shared-crate layout mismatch.

Gate: real cross-boundary calls preserve type identity, values, errors, ownership, and any async/callback contract.

## Step 5: Build and package the target matrix

1. Read `references/gradle-targets.md`; discover effective tasks with `./gradlew :module:tasks --all`.
2. JVM debug -> host binary only. `-PreleaseBuild=true` also expands desktop target builds; provision the cross toolchains before release/publication. Rust libraries live in JVM resources, not Gobley's separate runtime-classifier JAR scheme.
3. Android -> use AGP 9 `com.android.kotlin.multiplatform.library` with `kotlin { android { ... } }`; pin NDK and deliberate debug ABIs. Release still builds all supported Android ABIs. Verify APK/AAR native libraries and R8 rules separately from JVM host-test classpath libraries.
4. Native -> verify generated C headers, runtime cinterop identity/commonization, static linkage, deployment floors, and device/simulator architecture. With `cargo.prebuiltLibraries`, verify the Cargo-style directory layout and `.native-static-libs` sidecar next to each static library; see `references/gradle-targets.md`. Apply the Rustup linker override only to an evidenced LLVM mismatch.
5. Publish to a disposable repository and resolve a separate consumer when publication changes. Compile-only success does not prove the shared runtime's native library is packaged or loaded.

Gate: each claimed target executes generated calls through its delivered binaries and shared runtime.

## Step 6: Verify and report

1. Run Cargo checks/tests and target-specific Kotlin checks, then actual generated calls. For the bundled JVM example, prove integer result/boundary, typed error, Unicode buffer round trip, and object destruction behavior with `interopSmoke`.
2. Multi-module -> exchange the same shared object/record through each consumer. Async/custom/borrowed APIs -> exercise relevant cancellation, lift/lower, and byte boundaries on supported platforms.
3. Inspect final native resources/JNI libraries/frameworks and resolved runtime/dependency versions; exercise release separately from debug.
4. Copy `assets/interop-report.md`; record source pins, allocator review, module graph, target/host matrix, commands/artifacts, observed behavior, and unavailable evidence.
5. Keep unsupported/unavailable paths explicitly unverified. Generation alone is not Android/Native/device execution proof.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Repeat `--lock` for independent workspaces and set `--expected` from the selected OxiKT release. The checker reads resolved versions without running Cargo.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/check-uniffi-lock.py` | Check one workspace for the exact UniFFI version required by OxiKT 1.5.0. | `python3 scripts/check-uniffi-lock.py --lock path/to/Cargo.lock --expected 0.32.0 --json` |

## Examples

For a new host-JVM proof, copy `assets/Cargo.toml`, `assets/settings.gradle.kts`, and `assets/build.gradle.kts` to the project root, `assets/lib.rs` to `src/lib.rs`, and `assets/Smoke.kt` to `src/jvmMain/kotlin/Smoke.kt`. Use the example's Java 21 toolchain and a compatible wrapper:

```bash
./gradlew interopSmoke
```

Expect checked integer and error behavior, a Unicode buffer round trip, and explicit object destruction through the generated bindings. This proves only the host and variant exercised.

## Troubleshooting

- Missing generation mode / wrong Kotlin plugin -> select one generation mode and apply KMP in the owning module.
- Contract/API mismatch -> align exact UniFFI, generator/runtime/plugin and loaded crate; regenerate/repackage instead of disabling checks.
- Crash while transferring buffers -> inspect allocator and shared-crate ABI compatibility before changing bindings.
- Duplicate shared Kotlin types -> restore one owning module and disable external-crate generation for owned dependencies.
- Callback abort across modules -> use a supported defining-module boundary; no exception handler repairs a native process abort.
- Native unresolved cinterop / already-bound RustBuffer -> check commonization, matching plugin/runtime/generator versions, and shared header identity; retain the fixes introduced in 1.3.0–1.3.1.
- Missing native library / unsupported target / ABI / NDK / linker -> follow `references/gradle-targets.md`; fix the first artifact/toolchain boundary.
- Lock helper fails -> correct the selected lockfile/version graph; it cannot validate features, allocators, or runtime binaries.

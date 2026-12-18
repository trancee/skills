# Release pins, setup, and manual generation

## Establish the actual release

Current stable release: **OxiKT 1.5.0**, commit `a98174816d5cd3b71f89c5c87b140e1887563387`. From 1.4.0, all published coordinates and runtime namespaces changed. Read the [release notes](https://github.com/UbiqueInnovation/oxikt/releases/tag/v1.5.0), [tagged Rust workspace](https://github.com/UbiqueInnovation/oxikt/blob/v1.5.0/Cargo.toml), and [migration guide](https://docs.oxikt.dev/guide/migrating/).

Pin these as separate identities:

| Component | Baseline | Ownership |
| --- | --- | --- |
| Gradle plugin | `dev.oxikt.gradle.plugin` version `1.5.0` | version catalog/root/convention plugin |
| Kotlin shared runtime | `dev.oxikt:runtime:1.5.0` | automatically added, unless explicitly disabled |
| Binding generator | same `v1.5.0` tag/revision | plugin's default pinned Git source |
| Mozilla UniFFI | exactly `0.32.0` | Cargo manifest + resolved lockfile |

The generator crate is named `uniffi_bindgen_kotlin_multiplatform`; its executable is `uniffi-bindgen-kotlin-multiplatform`. Its manifest version is **0.0.0**, so CLI `--version` is not a release identity. Record Git revision/source, installation output, and binary checksum instead of treating `0.0.0` as the supported UniFFI version.

For a 1.3.x migration, change plugin ID/imports, runtime coordinates/imports, repository filters (`includeGroupAndSubgroups("dev.oxikt")`), ProGuard rules, and native `uniffi_runtime` names/overrides to `oxikt_runtime`. Generated packages default to `dev.oxikt.<namespace>`; explicitly set each old `package_name` only when retaining the generated API namespace is necessary. Regenerate and rebuild all participating modules together. Remove `buildWorkspaceLibraries = true` (workspace mode is now the default), or replace `false` with `buildMode = BuildMode.Individual`.

## Provision a compatible consumer

Documentation floors: Rust 1.91+, UniFFI 0.32.0 exactly, Gradle 9.6.1+, Kotlin 2.4.0+, JDK 17+, and AGP 9 only for Android. The pinned upstream tuple is Rust 1.97.1, Gradle 9.7.0, Kotlin 2.4.0, AGP 9.3.1. The plugin artifact targets JVM 17; its upstream daemon pin to JDK 25 is not a consumer JDK-25 requirement.

The bundled example keeps Kotlin 2.4.21. Its fully supported Gradle range intersects OxiKT's floor at 9.6.1–9.7.0 (AGP 9.0–9.3.1 for Android); retain Gradle 9.7.0. The v1.5.0 [version catalog](https://github.com/UbiqueInnovation/oxikt/blob/v1.5.0/gradle/libs.versions.toml) and [wrapper](https://github.com/UbiqueInnovation/oxikt/blob/v1.5.0/gradle/wrapper/gradle-wrapper.properties) retain upstream Kotlin 2.4.0, AGP 9.3.1, and Gradle 9.7.0; do not infer Kotlin 2.5 end-to-end verification.

Use Rustup for supported target/toolchain management, Maven Central in plugin and dependency repositories, Android SDK/NDK for Android, and capable native hosts/linkers. A preinstalled host Rust toolchain can build that host; it does not provide missing cross-target standard libraries or Rustup's linker helper.

```bash
cargo --version
rustc --version --verbose
rustup show active-toolchain
rustup target list --installed
java -version
./gradlew --version
```

Use project-scoped toolchain/version ownership; preserve the consumer's catalogs/wrapper. For the JVM example, copy Cargo/settings/build to project root, Rust to `src/lib.rs`, and Kotlin smoke to `src/jvmMain/kotlin/Smoke.kt`. Run `interopSmoke` with the compatible wrapper and example's Java 21 toolchain.

Keep automatic runtime and dependency insertion for the initial proof. It adds matching runtime, Okio, atomicfu, coroutines, and platform JNA. Do not copy Gobley's atomicfu compiler-plugin requirement into this consumer setup. Inspect the effective graph when overriding dependencies.

Sources: [requirements](https://docs.oxikt.dev/guide/requirements/), [getting started](https://docs.oxikt.dev/guide/getting-started/), [dependency ownership](https://docs.oxikt.dev/guide/configuration/dependencies/).

## Manual generator branch

Prefer Gradle's `installBindgen` and `buildBindings`, which provide runtime dependencies, target registration, and native packaging. A separate build system must own those responsibilities explicitly.

Install the exact supported source, not a similarly named registry package or the legacy Trixnity generator:

```bash
cargo install --git https://github.com/UbiqueInnovation/oxikt.git \
  --rev a98174816d5cd3b71f89c5c87b140e1887563387 --locked \
  --bin uniffi-bindgen-kotlin-multiplatform uniffi_bindgen_kotlin_multiplatform
uniffi-bindgen-kotlin-multiplatform --help
```

Library mode: run from the owning Cargo package/workspace because the CLI executes `cargo metadata` in its working directory.

```bash
uniffi-bindgen-kotlin-multiplatform --library path/to/libubique_core.so \
  --crate ubique_core --package-name example.ubique --out-dir build/bindings
```

`--out-dir` is required with `--library`; the library is the positional source. Do not combine `--lib-file` with `--library`. UDL mode takes a UDL positional source and optional `--lib-file`; preserve its Rust build-script/include scaffolding. `generateFromLibrary()` can also extract UDL metadata from a built crate.

Root TOML options live next to Cargo.toml, **not** under stock UniFFI's `[bindings.kotlin]`. `--package-name` overrides only the selected crate's package; other crates use their own TOML/package map. Keep one package owner.

```toml
package_name = "example.ubique"
generate_immutable_records = true
```

Normal generator output includes common/JVM/Android/Native Kotlin and `nativeInterop/cinterop/headers/<namespace>/...` plus shared `nativeInterop/cinterop/headers/common/common.h`. It imports `dev.oxikt.runtime.*`; copying generated Kotlin without the matching runtime is incomplete integration. The generator's `runtime` Cargo feature is for building the shared runtime itself, not ordinary consumer bindings.

`--metadata-no-deps` suppresses dependency graph resolution and can lose external types outside the workspace; use only after proving all needed type/package metadata remains available. Library filenames, Cargo package/library names, UniFFI namespaces, and Kotlin packages are distinct; inspect Cargo metadata instead of guessing.

Sources: [pinned CLI](https://github.com/UbiqueInnovation/oxikt/blob/v1.5.0/bindgen/src/main.rs), [bindgen architecture](https://docs.oxikt.dev/internals/bindgen/), [TOML options](https://docs.oxikt.dev/guide/configuration/uniffi-toml/).

# Versions and setup

## Release boundary

Inspected 2026-10-08: GitHub latest release and Cargo sparse registry agree on **Gobley 0.3.7**, commit `0309dc04fd8dbf89eb3cf9cd796c746b1979cce2`; its Cargo workspace pins **UniFFI =0.29.4**. The live bindgen table also lists 0.3.8/0.29.5, but that is not a published-release claim. Refresh release, registry, pinned manifest, and changes together before upgrading.

- [Release](https://github.com/gobley/gobley/releases/tag/v0.3.7)
- [Pinned Cargo workspace](https://github.com/gobley/gobley/blob/0309dc04fd8dbf89eb3cf9cd796c746b1979cce2/Cargo.toml)
- [Cargo sparse registry](https://index.crates.io/go/bl/gobley-uniffi-bindgen)
- [Bindgen version table](https://gobley.dev/docs/bindgen#versioning)
- [Release changes](https://github.com/gobley/gobley/blob/0309dc04fd8dbf89eb3cf9cd796c746b1979cce2/CHANGELOG.md)

0.3.7 repairs dependent dynamic-library loading lost in 0.3.6. 0.3.6 changes JNA mapping to direct mapping, removes `RustBufferByReference`, and uses JNA 5.18.1. Regenerate bindings and retest native dependency loading when crossing these versions; generated internals are not a stable hand-written API.

## Establish the toolchain tuple

The pinned upstream build uses Kotlin 2.1.10, AGP 8.7.3, and Gradle 8.12; this is source evidence, **not** a complete compatibility matrix or a ceiling for consumer Kotlin.

- [Pinned version catalog](https://github.com/gobley/gobley/blob/0309dc04fd8dbf89eb3cf9cd796c746b1979cce2/gradle/libs.versions.toml)
- [Pinned wrapper](https://github.com/gobley/gobley/blob/0309dc04fd8dbf89eb3cf9cd796c746b1979cce2/gradle/wrapper/gradle-wrapper.properties)
- [Tutorial](https://gobley.dev/docs/tutorial)
- [Development practices](https://gobley.dev/docs/common-development-practices)

Use `rust-toolchain.toml` for a project-scoped toolchain rather than changing the global Rust default. Manifest `rust-version` specifies MSRV, not an exact compiler. Rust edition 2024 requires a compatible compiler; do not mistake the bindgen documentation's historical Rust 1.72 minimum for the entire project's requirement.

Rustup is needed for Gobley's default automatic target installation. Custom/preinstalled toolchain -> explicitly apply `dev.gobley.rust` at the same release to expose `rust {}`; configure `rust.toolchainDirectory` and set `cargo.installTargetBeforeBuild = false` only after proving every required standard library/linker is provisioned. Cargo/UniFFI plugins alone do not expose this extension. A successful host build does not provision cross targets.

## Apply plugins at the owning module

Gobley plugins are published in Maven Central. `pluginManagement { repositories { mavenCentral(); gradlePluginPortal(); google() } }` affects plugins; dependency repositories are separate. Preserve the consumer's centralized repository policy.

```kotlin
plugins {
    kotlin("multiplatform") // version owned by consumer
    id("dev.gobley.cargo") version "0.3.7"
    id("dev.gobley.uniffi") version "0.3.7"
    kotlin("plugin.atomicfu") // same KGP version owner
}
cargo {
    packageDirectory = layout.projectDirectory.dir("rust")
}
uniffi {
    generateFromLibrary {
        packageName = "com.example.core"
    }
}
```

Cargo builds/links the crate; UniFFI generates bindings; Rust provides shared toolchain/linker/consumer configuration. Cargo alone can integrate an independently owned C ABI, but does not generate UniFFI APIs. Compose is optional.

The UniFFI plugin adds atomicfu, datetime, coroutines, and platform JNA dependencies by default using preferred versions. Existing constraints may win. `addDependencies=false` makes the consumer responsible for all generated imports. The Kotlin atomicfu compiler plugin remains part of the documented setup.

Sources: [Gradle plugins](https://gobley.dev/docs/gradle-plugins), [UniFFI plugin](https://gobley.dev/docs/gradle-plugins/uniffi), [pinned dependency wiring](https://github.com/gobley/gobley/blob/0309dc04fd8dbf89eb3cf9cd796c746b1979cce2/build-logic/gobley-gradle-uniffi/src/main/kotlin/UniFfiPlugin.kt).

## Tested scope

The bundled example ran only on Linux x64 with Kotlin/atomicfu 2.1.10, Gradle 8.12, JDK 21 and Rust 1.98.1. Android, Apple and other Native targets, minified releases, 16 KB devices and published consumers were not tested.

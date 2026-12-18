# Consumer setup and configuration

Sources: [quickstart](https://kotlinlang.org/docs/ksp-quickstart.html), [google/ksp README](https://github.com/google/ksp), and [KSP 2.3.0 release](https://github.com/google/ksp/releases/tag/2.3.0).

Current plugin:
```kotlin
plugins {
    kotlin("jvm") version kotlinVersion
    id("com.google.devtools.ksp") version "2.3.16"
}

dependencies {
    implementation(project(":annotations"))
    ksp(project(":processor"))
    // kspTest(project(":test-processor"))
}

ksp {
    arg("schemaDir", layout.projectDirectory.dir("schemas").asFile.path)
}
```

KSP 2.3+ versioning is independent from Kotlin's old `<kotlin>-<ksp>` format. KSP2 is no longer a compiler plugin; KSP1 has been removed. Still verify the release against exact Kotlin/KGP/AGP/Gradle through a real build.

Since [2.3.15](https://github.com/google/ksp/releases/tag/2.3.15), KSP enforces Gradle 8.13+ and KGP 2.2.10+. Android additionally requires AGP 8.12.0+, or 9.0.0-alpha14+ when using built-in Kotlin. Select the Gradle/runtime JDK from the intersection with project KGP/AGP support (e.g. Kotlin 2.5.0 itself requires Gradle 8.14+); do not infer JDK requirements from KSP's bytecode target. If AGP's built-in Kotlin reports an implicit dependency on KSP class output, check for the [2.3.16](https://github.com/google/ksp/releases/tag/2.3.16) fix before adding task wiring.

Processor configuration controls which compilation runs it; `implementation` controls generated/runtime API dependencies and does not run the processor. Keep processor artifacts off runtime unless they intentionally provide runtime classes.

KSP auto-registers generated Kotlin/Java/resource output with owning compilation. Manual `srcDir("build/generated/ksp/...")` commonly causes duplication/stale paths.

In 2.3.14, Project Isolation-compatible output registration follows Gradle's effective Isolated Projects state, including command-line overrides; `ksp.project.isolation.enabled=true` forces that codepath even when Gradle isolation is off. On KGP 2.3.0-Beta2+, that path uses `generatedKotlin` registration rather than legacy source directories. Let KSP select the path instead of adding manual generated directories. Sources: [isolation selection](https://github.com/google/ksp/blob/2.3.14/gradle-plugin/src/main/kotlin/com/google/devtools/ksp/gradle/utils/kgpUtils.kt), [registration](https://github.com/google/ksp/blob/2.3.14/gradle-plugin/src/main/kotlin/com/google/devtools/ksp/gradle/KspSubplugin.kt).

Options are Gradle task inputs. Make paths relocatable, values stable, and secrets absent. Read options from `SymbolProcessorEnvironment.options`; reject missing/invalid required options with actionable diagnostics.

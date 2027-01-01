# Dokka Gradle plugin v2

Sources: [Gradle guide](https://kotlinlang.org/docs/dokka-gradle.html), [options](https://kotlinlang.org/docs/dokka-gradle-configuration-options.html).

The selected KGP sets stricter limits than Dokka does. For example, KGP 2.5.0 fully supports Gradle 8.14–9.8.1 and AGP 8.8.2–9.4.1.

```kotlin
plugins {
    id("org.jetbrains.dokka") version "2.3.1"
}

dokka {
    moduleName.set("Library")
    dokkaPublications.html {
        outputDirectory.set(layout.buildDirectory.dir("dokka/html"))
        failOnWarning.set(true)
    }
    dokkaSourceSets.configureEach {
        includes.from("MODULE.md")
        reportUndocumented.set(true)
    }
}
```

## Tasks

- `dokkaGenerate`: all formats of the applied plugins.
- `dokkaGeneratePublicationHtml`: HTML only. Use this one as input for another task, because it declares its output directory.
- `dokkaGeneratePublicationJavadoc`: needs the plugin `org.jetbrains.dokka-javadoc` at the same version.
- `dokkaGenerateHtml`: an alias for the IDE. Do not wire other tasks to it.

## Several projects

Apply Dokka to every documented child through the convention plugin, then aggregate in one project:

```kotlin
dependencies {
    dokka(project(":api"))
    dokka(project(":implementation"))
}
```

DGP v2 keeps the full nested project path in the output, so URLs change compared with v1. Set `modulePath` only to keep an old URL. Avoid `subprojects {}` and `allprojects {}`, which break Project Isolation.

## Source sets

Source roots, classpaths, names and platforms come from the Kotlin and Android plugins. Use `dokkaSourceSets.named("main")` or `configureEach` for policy settings. Since 2.3.0, Wasm targets are labeled `WasmWasi` or `WasmJs`.

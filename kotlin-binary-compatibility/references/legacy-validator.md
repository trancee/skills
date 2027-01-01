# Legacy binary-compatibility-validator

[0.18.2](https://github.com/Kotlin/binary-compatibility-validator) is the current release. The plugin is in maintenance mode.

```kotlin
plugins {
    id("org.jetbrains.kotlinx.binary-compatibility-validator") version "0.18.2"
}

apiValidation {
    ignoredProjects.add("benchmarks")
    ignoredPackages.add("com.example.internal")
    ignoredClasses.add("com.example.BuildConfig")
    nonPublicMarkers.add("com.example.InternalApi")
}
```

Apply it once in the root project; it configures the subprojects.

- `apiCheck` compares with the reference and is part of `check`.
- `apiDump` overwrites the reference files, by default in `api/` (`apiDumpDirectory` changes this).
- `validationDisabled = true` turns validation off without failing anything.

## Transformed JARs

Dumps use compiled classes by default. For a shaded or relocated JAR, set `inputJar` on the `apiBuild` task to the archive of `jar`, `jvmJar` or `shadowJar`.

## KLib

KLib validation needs Kotlin 1.9.20+ and explicit opt-in:

```kotlin
apiValidation {
    @OptIn(kotlinx.validation.ExperimentalBCVApi::class)
    klib {
        enabled = true
        strictValidation = true
    }
}
```

It writes `<project>.klib.api`. Without `strictValidation`, targets the host cannot compile are inferred. Set `rootProject.name`, because the library name is written to the dump.

# Spotless Gradle integration

Sources: [plugin guide](https://github.com/diffplug/spotless/tree/main/plugin-gradle), [changelog](https://github.com/diffplug/spotless/blob/main/plugin-gradle/CHANGES.md).

## Version boundaries

| Plugin | Change |
|---|---|
| 6.13.0 and older | Last line for JRE 8. Use 7.2.1 or older for JRE 11. |
| 8.0.0 | Needs Java 17. `removeWildcardImports` is renamed `forbidWildcardImports`. Lint suppression paths must use `/`. |
| 8.1.0 | Needs Gradle 8.1. ktlint below 1.0 is dropped. |
| 8.5.1 | Fixes a shell injection in `setLicenseHeaderYearsFromGitHistory`. Upgrade if you use it. |
| 8.7.0 | `toggleOffOn` no longer disables lint-only steps, so new lint failures can appear. |
| 8.10.1 | Fixes npm 12 failing with `EUNKNOWNCONFIG`. Fixes `targetExclude` silently excluding nothing when given a Gradle `Directory`. |
| 8.10.3 | The old id `com.diffplug.gradle.spotless` is no longer published and fails with `Plugin [id: 'com.diffplug.gradle.spotless'] was not found`. Use `com.diffplug.spotless`. Many default formatters move up (google-java-format 1.36.1, palantir 2.98, scalafmt 3.11.5). |
| 8.10.4 | ktfmt 0.65 moves to `org.jetbrains.kotlinx:ktfmt`; check mirrors and allowlists. Fixes `expandWildcardImports` writing code that does not compile. |
| 8.11.0 | google-java-format 2.0.0 by default. |
| 8.12.0 | `spotlessApply` is UP-TO-DATE when it rewrote nothing. Fixes false `There were 0 lint error(s)` failures, and imports used only in `///` comments being removed. |

## Install

```kotlin
plugins {
    id("com.diffplug.spotless") version "8.12.0"
}

spotless {
    format("misc") {
        target("*.gradle.kts", ".gitattributes", ".gitignore")
        trimTrailingWhitespace()
        endWithNewline()
    }
    java {
        googleJavaFormat("2.0.0")
    }
}
```

Put this in the existing convention plugin if there is one. Applying it only to the root project does not format subprojects. Android and `java-gradle-plugin` Java sources are not found reliably, so set `target("src/*/java/**/*.java")`. Generic formats always need a target.

## Run

- `./gradlew :module:spotlessCheck` or `spotlessApply` runs all formats of one project.
- `./gradlew :module:spotlessJavaCheck` runs one format.
- `check` depends on `spotlessCheck` unless `enforceCheck(false)` is set. If it is, confirm that CI runs `spotlessCheck` itself.
- `./gradlew spotlessApply -PspotlessIdeHook=/abs/A.java,/abs/B.java` limits the files. Several paths need 8.2.0+. Gradle has never read `-PspotlessFiles`; that is a Maven option, and here it does nothing.
- From 8.12.0, apply lists changed paths in `build/spotless/<taskName>-changed-files.txt`. Use the `changedFilesReport` output for automation instead of parsing logs.

## Caching and parallel builds

- `spotlessPredeclare` on the root project must declare every formatter used. It does not work with isolated projects; those need 8.3.0+ without predeclared dependencies.
- A custom step needs its version bumped through the documented API when its code changes. Otherwise Gradle reuses stale results.

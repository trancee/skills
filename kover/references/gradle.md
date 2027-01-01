# Gradle details

Source: [Gradle plugin](https://kotlin.github.io/kotlinx-kover/gradle-plugin/).

## Tasks

`koverHtmlReport`, `koverXmlReport` (JaCoCo-compatible), `koverBinaryReport` (IC format), `koverLog` and `koverVerify` use the total variant. Append a variant name for a named one: `koverVerifyRelease`. `onCheck = true` attaches a report to `check`.

## Variants

Each Android build variant has a report variant; total combines all of them. For a KMP module with Android and JVM, build a custom one:

```kotlin
kover {
    currentProject {
        createVariant("custom") {
            add("debug")
            add("jvm")
        }
    }
}
```

## Report paths

```kotlin
kover {
    reports {
        total {
            html { htmlDir = layout.buildDirectory.dir("reports/kover/html") }
            xml { xmlFile = layout.buildDirectory.file("reports/kover/report.xml") }
        }
    }
}
```

## Filters

- Filters use fully qualified JVM class names, not paths. `*` and `**` match any characters, `?` matches one.
- Excludes win over includes. Types are `classes`, `annotatedBy` and `inheritedFrom`.
- Filters of `total` or a named variant **replace** the common ones. An empty `filters {}` there clears them.
- `includedSourceSets` and `excludedSourceSets` select source sets. Exclusion wins.
- `disableForTestTasks` removes a test task: it is not instrumented, and report tasks do not run it.

| Setting | Effect |
| --- | --- |
| Report `excludes` | The class disappears from reports and verification |
| `currentProject.instrumentation.excludedClasses` | The bytecode is unchanged, but the class stays in the report with 0% |

## Verification rules

| Setting | Values (default first) |
| --- | --- |
| Unit | `LINE`, `INSTRUCTION`, `BRANCH` |
| Aggregation | `COVERED_PERCENTAGE`, `MISSED_PERCENTAGE`, `COVERED_COUNT`, `MISSED_COUNT` |
| Grouping | `APPLICATION`, `CLASS`, `PACKAGE` |

`reports.verify` applies to all variants, `total.verify` only to total, and `variant("release").verify` only to that variant. With the default grouping, one well-tested package can hide an untested one. `warningInsteadOfFailure = true` makes the gate non-blocking.

## Engine

`useJacoco("<VERSION>")` replaces the Kover engine. Annotation and inheritance filters differ.

## Settings plugin

`org.jetbrains.kotlinx.kover.aggregation` is a prototype with an unstable DSL. It includes only classes compiled and tests run in the same invocation with `-Pkover`. Do not use it for production builds.

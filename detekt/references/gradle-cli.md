# Gradle, CLI, reports and CI

## Gradle

```kotlin
plugins { id("dev.detekt") version "2.0.0-alpha.8" }
repositories { mavenCentral() }
detekt {
    config.setFrom(file("config/detekt/detekt.yml"))
    buildUponDefaultConfig = true
}
```

For 1.x, use `io.gitlab.arturbosch.detekt`. `toolVersion` selects a different engine version; leave it out to use the plugin's version.

[Alpha.8](https://github.com/detekt/detekt/releases/tag/v2.0.0-alpha.8) analyzes with Kotlin 2.5.0. It was built with Gradle 9.9.4 and AGP 9.5.3 and tested up to JDK 25; these are not minimum versions.

## Configuration file

- Your file replaces all defaults unless `buildUponDefaultConfig = true`. With it, keep only your overrides. `detektGenerateConfig` writes the complete default file.
- `allRules = true` also enables unstable rules.
- Severity: a rule value overrides its rule set, and the default is `error`.
- With validation on, unknown keys fail. List the keys of custom rules under `config.excludes`.
- Threshold keys differ between majors; 2.x mostly uses names that start with `allowed`.

```yaml
config:
  validation: true
  warningsAsErrors: true
complexity:
  severity: warning
  LongMethod:
    severity: error
    excludes: ['**/generated/**']
```

`failOnSeverity` accepts `Error`, `Warning`, `Info` or `Never`. `ignoreFailures = true` makes the task pass with findings.

## Reports

Files are written to `build/reports/detekt/`.

| 1.x ID | 2.x ID |
| --- | --- |
| `xml` | `checkstyle` |
| `md` | `markdown` |
| `html`, `sarif` | unchanged |
| `txt` | removed |

```kotlin
tasks.withType<dev.detekt.gradle.Detekt>().configureEach {
    reports {
        checkstyle.required.set(true)
        sarif.required.set(true)
    }
}
```

- Set `basePath` to get relative paths in Checkstyle and SARIF. Code scanning cannot map absolute paths.
- To merge module reports, register `ReportMergeTask` from the same release. It needs Gradle 7.4+. Run with `--continue`, or the first module with findings prevents the merge.

## CLI

Full analysis in 2.x needs `--analysis-mode full --classpath ... --jvm-target ...`. Write reports with `--report id:path`.

| Exit code | Meaning |
| --- | --- |
| 0 | no findings |
| 1 | unexpected error |
| 2 | findings |
| 3 | invalid configuration |

These codes apply to the CLI, not to the Gradle wrapper.

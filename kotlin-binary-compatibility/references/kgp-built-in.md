# Built-in KGP validation: details

Examples use the KGP 2.4.0+ DSL. For older versions, translate names with the version table in [SKILL.md](../SKILL.md#built-in-validation-by-kgp-version).

```kotlin
kotlin {
    @OptIn(org.jetbrains.kotlin.gradle.dsl.abi.ExperimentalAbiValidation::class)
    abiValidation {
        filters {
            exclude {
                byNames.add("**.InternalUtils")
                annotatedWith.add("com.example.InternalApi")
            }
            include {
                byNames.add("com.example.api.**")
            }
        }
        keepLocallyUnsupportedTargets.set(false)
    }
}
```

## Filters

- In `byNames`, `**` crosses periods, `*` stays within one name segment, and `?` matches one character.
- `annotatedWith` works only for annotations with BINARY or RUNTIME retention.
- Exclusions win. When any inclusion rule exists, a declaration must match one or have a member that matches.
- Check one excluded and one included declaration in the dump. A broad filter hides later breaks.

## Dumps

References are stored in the module's `api/` directory as `<project>.api` (JVM) and `<project>.klib.api` (KLib). When there is more than one JVM target, or a JVM target plus Android, each target has its own subdirectory. Keep project, module and target names stable because they affect paths and content.

With KGP 2.4.0+, a project that selects a compiler older than 2.4.0-Beta2 uses a separate compatibility toolchain for dumps, because those compilers have no ABI validation toolchain.

## Unsupported targets

`keepLocallyUnsupportedTargets` defaults to `true`. Declarations for targets the host cannot compile are taken from the reference dump or inferred from the other targets. The result can be wrong in both directions:

- A declaration added only to an Apple source set is missing from a dump made on Linux.
- A declaration added to every target that Linux can compile, but not to Apple, is wrongly recorded for Apple too.

With `false`, the dump fails on such a host. Before a release, run the check on a host that compiles every published target.

## Android

- Kotlin/Android and the older Android target in KMP use the `release` compilation.
- KGP 2.4.20 (KT-85950) added the `com.android.kotlin.multiplatform.library` target. Versions 2.4.0 and 2.4.10 do not recognize it as an Android target.

## Published artifacts

`binariesSource` (2.4.0+) selects what is inspected:

- `MAIN_COMPILATION` is the default: compiler output, before shading or relocation.
- `NON_TEST_COMPILATIONS` covers every compilation without `test` in its name.
- `MAVEN_PUBLICATIONS` inspects published artifacts that have no classifier. It reports an error when `maven-publish` is not applied or when the project has an Android target.

Set it with `binariesSource.set(org.jetbrains.kotlin.gradle.dsl.abi.BinariesSource.MAVEN_PUBLICATIONS)` when the release JAR is transformed after compilation, then compare the dump with the JAR contents.

# SKIE configuration

## Rule precedence

```kotlin
import co.touchlab.skie.configuration.FlowInterop

skie {
    features {
        group { FlowInterop.Enabled(false) }
        group("com.example.api") { FlowInterop.Enabled(true) }
    }
}
```
The `group` argument is a prefix of the fully qualified name, not an exact class name. The last matching value wins, so add a later, narrower group to undo an accidental match.

Annotations override Gradle rules unless the group uses `group("prefix", overridesAnnotations = true)`.

Annotate your own declarations:
```kotlin
import co.touchlab.skie.configuration.annotations.FlowInterop

@FlowInterop.Enabled
fun values(): Flow<Int> = flowOf(1)
```
The annotations are a separate artifact with the same version as the plugin:
```kotlin
commonMain.dependencies {
    implementation("co.touchlab.skie:configuration-annotations:<SKIE_VERSION>")
}
```
Declarations from dependencies can only be configured with Gradle rules.

Since [0.10.15](https://skie.touchlab.co/changelog/0.10.15), FlowInterop annotations also work on constructors.

## Feature switches

Defaults (read at 0.10.14):
- `EnumInterop.Enabled(true)`; `LegacyCaseName(false)`
- `SealedInterop.Enabled(true)`; `ExportEntireHierarchy(true)`
- `FunctionInterop.FileScopeConversion.Enabled(true)`; `LegacyName(false)`
- `features.coroutinesInterop=true`; required by the two features below
- `SuspendInterop.Enabled(true)`
- `FlowInterop.Enabled(true)`
- `DefaultArgumentInterop.Enabled(false)`; at most 5 default arguments

Disable entire plugin without deleting config:
```kotlin
skie { isEnabled.set(false) }
```

## Analytics

Stop the upload but keep the local JSON:
```kotlin
skie { analytics { disableUpload.set(true) } }
```
Stop capture and upload:
```kotlin
skie { analytics { enabled.set(false) } }
```
The local files are in `build/skie/<framework>/<architecture>/analytics` after the link task. Single flags: `additionalConfigurationFlags`, `suppressedConfigurationFlags`; read [Analytics](https://skie.touchlab.co/Analytics).

## Distributable framework

The default framework works only on the machine that built it. For binary distribution:
```kotlin
skie { build { produceDistributableFramework() } }
```
This enables Swift library evolution, no Clang module breadcrumbs for static frameworks, and relative project source paths. Read [Swift compiler config](https://skie.touchlab.co/configuration/swift-compiler) before overriding components.

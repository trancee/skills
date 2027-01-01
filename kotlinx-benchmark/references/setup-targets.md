# Target setup

The plugin comes from the Gradle Plugin Portal and the runtime from Maven Central. Both must have the same version. No separate KSP plugin is needed.

## Multiplatform

```kotlin
plugins {
    kotlin("multiplatform") version "2.2.0"
    id("org.jetbrains.kotlinx.benchmark") version "0.6.0"
}

kotlin {
    jvm()
    js { nodejs() }
    sourceSets.commonMain.dependencies {
        implementation("org.jetbrains.kotlinx:kotlinx-benchmark-runtime:0.6.0")
    }
}

benchmark {
    targets {
        register("jvm")
        register("js")
    }
}
```

Common benchmarks run on every registered target.

To keep benchmarks out of the main compilation, create a compilation that calls `associateWith(main)`. Register the name of its default source set, for example `jvmBenchmark`, not the target name.

## JVM

Register `main`, or the name of a dedicated source set. JMH generates subclasses, so Kotlin benchmark classes must be open:

```kotlin
plugins {
    kotlin("plugin.allopen") version "2.2.0"
}

allOpen {
    annotation("org.openjdk.jmh.annotations.State")
}
```

`jmhVersion` on `JvmBenchmarkTarget`, or the project property `benchmarks_jmh_version`, replaces the default 1.37. Different JMH versions in one project are not supported and can fail at runtime.

## JS and Wasm

- Configure `nodejs()` for the target.
- JS uses benchmark.js by default. Select the built-in runner with `jsBenchmarksExecutor = JsBenchmarksExecutor.BuiltIn` on `JsBenchmarkTarget`. For JS, `jsUseBridge` has an effect only with that runner.
- Wasm is guaranteed only for the Kotlin version used to build the release: 2.2.0 for both 0.5.0 and 0.6.0.

## Native

Only the host target can run. The binary is a release build by default; `buildType = NativeBuildType.DEBUG` on `NativeBenchmarkTarget` is for diagnosis only.

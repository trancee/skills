---
name: robolectric
description: "Runs Robolectric Android JVM tests. Use for Gradle/CI setup, resources, lifecycle, PAUSED loopers, SDK/qualifier matrices, AndroidX and custom shadows. Don't use for device or hardware validation."
compatibility: "Android JVM test module with compatible Gradle/AGP/JDK and Android SDK. Baseline Robolectric 4.18.1/JUnit 4; supported runtime SDKs 24–37. APIs 34–35 require worker Java 17+, APIs 36–37 Java 21+. Runtime framework jars need network access or explicit offline provisioning; native features have host constraints."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "test-design"
  source: "https://robolectric.org/"
  sourceVersion: "Robolectric 4.18.1@5e21663ebd93d360805c8007d18242166efa525a; 4.18.1 and 4.18 release notes; 4.17 source/docs and smoke evidence retained"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-31T14:54:05+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:39+01:00"
---

# Robolectric

## Purpose

Test Android framework-dependent behavior on a host JVM, with known runtime SDK coverage.

## Prerequisites

An Android module with compatible Gradle, AGP and Android SDK, and a JUnit 4 capable test engine. Robolectric 4.18.1 supports runtime SDKs 24–37. The test worker needs Java 17+ for APIs 34–35 and Java 21+ for APIs 36–37. Framework jars are downloaded at test time unless provisioned offline.

## Limitations

Real permissions, system services, Bluetooth, GPU, OEM and cross-app behavior need a device. A shadow that records a call does not prove that Android executed it. Keep pure Kotlin or Java logic in ordinary unit tests.

## Setup

Merge [assets/gradle-setup.gradle.kts](assets/gradle-setup.gradle.kts) into the module. It adds the test dependencies, `isIncludeAndroidResources` and the JVM opens needed on JDK 17+ workers. Put tests in `src/test`, then run:

```bash
./gradlew :app:testDebugUnitTest --tests 'com.example.FeatureTest' --stacktrace
./gradlew :app:testDebugUnitTest
```

Read the executed cases in the XML report. Then run the whole task, because state that leaks between tests shows up only there.

- SDK and JDK choice, JUnit engines, config precedence, offline CI, failures: [configuration and CI](references/configuration-ci.md)
- Lifecycle, loopers, qualifiers, Compose, custom shadows, native graphics: [Android testing](references/android-testing.md)
- A complete runnable module: [examples](references/examples.md)

Use `kotlin-gradle` for general build migration and `kotlin-coroutines` for dispatcher and scope design.

## Traps

- **Green with no coverage.** `robolectric.enabledSdks` filters the requested SDKs; it does not add any. A CI filter that does not match removes test variants without an error.
- **Two offline switches.** Gradle `--offline` does not stop Robolectric from downloading framework jars.
- **Wrong JDK.** The test worker's JDK and JVM args count, not those of the Gradle daemon. `org.gradle.jvmargs` and `-D` flags do not reach the worker.
- **Hidden setup errors.** `returnDefaultValues` and `Config.NONE` hide a missing runner or missing resources. Fix the setup.
- **PAUSED covers Loopers only.** Coroutine schedulers, the Compose clock, injected clocks and executors each need their own control.
- **Fake drawing.** `LEGACY` graphics is mostly no-ops. Assert pixels only in `NATIVE` mode.

## Version boundaries

| Version | Change |
|---|---|
| 4.17 | Adds SDK 37. Removes `AndroidVersions`; use `Build` constants. `LEGACY` loopers do not support API 37. `ShadowCameraCharacteristics.set(Key, T)` is typed. |
| 4.18 | Drops SDK 23. Removes `shadows-httpclient`, `@TextLayoutMode` and `ShadowRemoteCallbackList`; `org.apache.http` is no longer instrumented. `HttpResponseCache.install()` now also sets `ResponseCache.getDefault()`. Conscrypt is on by default on Mac arm64. Native resources work on SDK 36 and above, and native code runs on Linux arm64. |
| 4.18.1 | Fixes task times on newer SDKs and off the Looper thread, stale Choreographer callbacks, and content providers of lazily created applications. `ShadowServiceManager.waitForService` now really blocks. Opt-in: `robolectric.bindRealServices=true`, `robolectric.installDefaultUncaughtExceptionHandler=true`. |
| [4.19-beta-1](https://github.com/robolectric/robolectric/releases/tag/robolectric-4.19-beta-1) (prerelease) | Removes `SQLiteMode.Mode.LEGACY`, `RoboCursor`, `BaseCursor`, `ShadowContentResolver.setCursor` (use `ContentProviderBuilder`), `ShadowCursorWindow` and `ShadowBuild.setVersionSdkIntFull`. Adds experimental Jupiter support. `KeyStore.getInstance("AndroidKeyStore")` works on SDK 31+; opt out with `robolectric.enableAndroidKeyStore=false`. |

Stay on 4.18.1 unless the project accepts a prerelease. Sources: [releases](https://github.com/robolectric/robolectric/releases), [setup](https://robolectric.org/getting-started/). Release notes override older README examples.

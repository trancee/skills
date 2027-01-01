# Runnable example

Use a disposable Android application module with namespace `example.robolectric`, `compileSdk` 34 or higher, and `minSdk` 24. It needs the `google()` and `mavenCentral()` repositories. Merge `assets/gradle-setup.gradle.kts` and copy:

| Asset | Destination |
|---|---|
| assets/CounterActivity.java | src/main/java/example/robolectric/CounterActivity.java |
| assets/CounterActivityTest.java | src/test/java/example/robolectric/CounterActivityTest.java |
| assets/AndroidManifest.xml | src/main/AndroidManifest.xml |
| assets/counter.xml | src/main/res/layout/counter.xml |
| assets/strings.xml | src/main/res/values/strings.xml |
| assets/strings-fr.xml | src/main/res/values-fr/strings.xml |
| assets/NativeGraphicsTest.java | src/test/java/example/robolectric/NativeGraphicsTest.java |

Run `testDebugUnitTest`. Expect seven passing invocations:

- `CounterActivityTest` has three tests, each on APIs 33 and 34: the label changes at 1000 ms and not at 999 ms; the count survives recreation; French resources give the French label.
- `NativeGraphicsTest` runs on API 34 and checks a red pixel inside and a transparent pixel outside a rectangle.

This passed earlier with Robolectric 4.17, JUnit 4.13.2, AGP 9.3.0, Gradle 9.6.1, JDK 21, compileSdk 37, targetSdk 34 and minSdk 23 on Linux x86_64. It has not been rerun with the 4.18.1 pinned in the setup asset.

In Kotlin, write `@RunWith(RobolectricTestRunner::class)`, `@Config(sdk = [33, 34])` and `controller.use { ... }`.

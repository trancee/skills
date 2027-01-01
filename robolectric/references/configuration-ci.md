# Configuration and CI

## Runtime SDK and worker JDK

`compileSdk` and installed SDK platforms do not decide what Robolectric can run. The default test SDK follows `targetSdk`, so a target newer than the supported range needs an explicit `sdk`.

| Runtime SDK | Java needed by the SDK jar |
|---|---:|
| 24–28 | 8 |
| 29–33 | 9 |
| 34–35 | 17 |
| 36–37 | 21 |

Robolectric itself uses Java 11 bytecode, so the Java 8 and 9 rows do not make it run there. The table comes from the [4.17 SDK provider](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/robolectric/src/main/java/org/robolectric/plugins/DefaultSdkProvider.java), without SDK 23, which 4.18 dropped.

Choose SDKs with `@Config(sdk = {33, 34})`, or `sdk=33,34` in properties. Do not combine `sdk` with `minSdk` or `maxSdk` in one configuration.

## Configuration precedence

Order, weakest first: `robolectric.properties` at the classpath root, then per package (`src/test/resources/<package>/robolectric.properties`), base class, class, method. Fields merge differently:

- An explicit `sdk` replaces the earlier choice. Qualifiers replace, and `+` qualifiers add.
- `shadows` and `instrumentedPackages` add up. `shadows = {}` does not remove a suite-wide shadow; move it to a narrower scope.
- Empty or default values inherit. They do not clear.

Old tutorials use `libraries`, `assetDir`, `resourceDir` and `packageName` in `@Config`. These fields no longer exist.

Sources: [configuring](https://robolectric.org/configuring/), [Config](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/annotations/src/main/java/org/robolectric/annotation/Config.java).

## JUnit engines

- **4.18.1 and older:** only JUnit 4. A Jupiter `@Test` does not use the JUnit 4 runner. If the module has `useJUnitPlatform()`, add the Vintage engine and platform launcher to `testRuntimeOnly`, and keep Robolectric tests on `org.junit.Test`.
- **4.19-beta-1:** the experimental artifact `org.robolectric:junit-platform` adds `@ExtendWith(RobolectricExtension.class)`. It needs JUnit 5.14+ or 6 (JUnit 6 needs Java 17). A Jupiter class that still has `@Rule` or `@ClassRule` fails with an explanation. Vintage tests can stay beside it.

## Offline runs

With the default resolver, jars are cached in the worker's `maven.repo.local`, else the `localRepository` of `~/.m2/settings.xml`, else `~/.m2/repository`. Warm every SDK you test.

For a fully offline run, put the exact jars of the selected release in one **flat** directory:

```kotlin
android.testOptions.unitTests.all {
    it.systemProperty("robolectric.offline", "true")
    it.systemProperty("robolectric.dependency.dir", file("ci/robolectric-jars").absolutePath)
}
```

- `dependency.dir` selects local files even without `offline=true`.
- `offline=true` without a directory looks in the worker's current directory, not in the Maven cache.
- Jar names contain an instrumentation suffix that changes between releases (4.17 used `i7`).
- Keep `robolectric.usePreinstrumentedJars=true`.
- Prove it with the network off and all SDK variants executed. A warm online run proves nothing.

For a mirror or proxy, set `robolectric.dependency.repo.id`, `.repo.url`, `.repo.username`, `.repo.password`, `.proxy.host` and `.proxy.port` as system properties on the test task. Take credentials from the secret store.

Sources: [resolver](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/robolectric/src/main/java/org/robolectric/plugins/LegacyDependencyResolver.java), [flat names](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/robolectric/src/main/java/org/robolectric/internal/dependency/LocalDependencyResolver.java).

## Failures

| Symptom | Likely cause |
|---|---|
| No tests, or SDK variants missing | `enabledSdks` filter, wrong JUnit import, missing Vintage engine |
| `Stub!` or "method not mocked" | The Robolectric runner did not run |
| Unknown SDK, or a newer Java is required | Robolectric release or worker JDK too old for that SDK |
| `ResourceNotFound`, missing Activity, bad theme | `isIncludeAndroidResources` is off, or wrong variant manifest, namespace or theme |
| Fetch, TLS or proxy failure | The runtime resolver, not Gradle. Do not disable TLS checks. On Mac arm64, 4.18 also changed the default security provider. |
| Native library fails to load | OS, architecture or a temp directory without execute permission. Do not fall back to `LEGACY` graphics. |
| Reflection or module access error | The setup asset's opens are missing on the test worker |
| "Main looper has queued unexecuted runnables" | Advance the looper to the deadline, and dispose the component. Do not drain everything. |

Set `robolectric.logging.enabled=true` on the worker to see how the framework and resources are resolved.

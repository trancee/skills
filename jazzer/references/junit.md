# JUnit integration

Sources at v0.30.0: [README](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/README.md), [FuzzTest](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/src/main/java/com/code_intelligence/jazzer/junit/FuzzTest.java), [configuration](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/docs/arguments-and-configuration-options.md).

## Dependency

Use test scope, although README snippets show `implementation`.

- **Maven:** `com.code-intelligence:jazzer-junit:0.30.0`. Import the JUnit BOM to align API, params, engine and Platform launcher. Jazzer 0.30.0 brings JUnit 5.9/Platform 1.9 artifacts; updating only the `junit-jupiter` aggregate broke discovery with a missing `TempDirFactory` in the probe. The bundled POM uses BOM 5.11.4. The upstream example POM still pins Jazzer 0.24.0.
- **Gradle:** `testImplementation("com.code-intelligence:jazzer-junit:0.30.0")` and `useJUnitPlatform()`. In a KMP project this works only for a JVM test target.
- **Bazel:** use [rules_fuzzing](https://github.com/bazelbuild/rules_fuzzing#java-fuzzing) or the [JUnit example](https://github.com/CodeIntelligenceTesting/example-bazel-junit). Maven corpus paths do not work in a Bazel sandbox.

## Fuzz method

`@FuzzTest` replaces `@Test`. Put seed annotations such as `@MethodSource` **before** `@FuzzTest`. Jazzer's argument provider must run last; otherwise fuzzing mode fails at startup although regression mode passed.

For the disposable Maven probe, copy `assets/pom.xml` to a new directory and `assets/SortFuzzTest.java` to `src/test/java/example/SortFuzzTest.java`. Create `src/test/resources/example/SortFuzzTestInputs/sortPreservesValues` first, so that findings are saved there.

## Run

```bash
# Regression: empty input, seeds and saved findings
mvn -Dtest=example.SortFuzzTest test
# Fuzzing: exactly one method
JAZZER_FUZZ=1 mvn '-Dtest=example.SortFuzzTest#sortPreservesValues' test
```

```bash
./gradlew test --tests 'example.SortFuzzTest'
JAZZER_FUZZ=1 ./gradlew test --tests 'example.SortFuzzTest.sortPreservesValues' --rerun-tasks
```

- `@FuzzTest` runs for five minutes by default, and `maxExecutions=0` means no count limit. `jazzer.max_duration` and `jazzer.max_executions` override the annotation.
- Gradle does not pass `-D` options to forked test workers. Set `environment` or `systemProperty` on the test task, and check the log that the worker received them.
- Unset `JAZZER_FUZZ` for regression runs. Older Javadoc describes other values differently, so use exactly `1` for fuzzing.
- Run one process per fuzz target. The other fuzz methods are skipped, and the suite can still pass.
- `JAZZER_COVERAGE=1` adds the generated corpus to a regression run. It is not fuzzing.

## Corpus and findings

- Generated corpus: `.cifuzz-corpus/example.SortFuzzTest/sortPreservesValues`
- Findings: `src/test/resources/example/SortFuzzTestInputs/sortPreservesValues`, or the working directory if that is missing
- Mark both as binary in `.gitattributes`, for example `src/test/resources/example/SortFuzzTestInputs/** binary`. Text normalization destroys entries.
- Replay saved entries after you change the method signature. Startup warnings can mean that a seed was ignored.

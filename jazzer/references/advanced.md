# Configuration, detectors, JNI and source builds

Sources: [options](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/docs/arguments-and-configuration-options.md), [advanced](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/docs/advanced.md), [contributing](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/CONTRIBUTING.md), [BugDetectors API](https://codeintelligencetesting.github.io/jazzer-docs/jazzer-api/com/code_intelligence/jazzer/api/BugDetectors.html).

## Options

Later sources win: default, `META-INF/MANIFEST.MF` attribute, `JAZZER_SOME_OPT` environment variable, `jazzer.some_opt` JVM property, JUnit configuration parameter, `--some_opt`.

- `--instrumentation_includes`/`excludes` control coverage. `--custom_hook_includes`/`excludes` are separate.
- `-use_value_profile=1` helps with hard comparisons once the code is reached.
- `--keep_going=N` collects several findings. With `0`, only another limit stops the run. A dedup token groups stack traces, not root causes.
- Autofuzz and Jazzer's JaCoCo export are deprecated. Use explicit targets and a separate JaCoCo run.

## Bug detectors

- Detectors for SSRF, path traversal, command injection and others are hooks. They report; they do not contain the process.
- To permit a test server or directory, use `BugDetectors` for that resource only. Do not disable the detector.
- Put custom `@MethodHook` classes in a separate JAR on the classpath so that Jazzer can add it to the bootstrap loader. Load them with `--custom_hooks` or the `Jazzer-Hook-Classes` manifest attribute.
- Hooks that replace checksums or random numbers change semantics. Confirm a finding without them where possible.

## JNI code

- Build reachable native libraries with `-fsanitize=fuzzer-no-link`. That adds coverage only, not a sanitizer.
- ASan: `-fsanitize=fuzzer-no-link,address`, run with `--asan`.
- UBSan: `-fsanitize=fuzzer-no-link,undefined -fno-sanitize-recover=all`, run with `--ubsan`. Without the second flag, reports do not fail the run.
- Jazzer uses the clang on `PATH` unless `CC` is set, and it must match the compiler of the library. `JAZZER_NATIVE_SANITIZERS_DIR` selects other runtimes.
- LeakSanitizer is disabled because the JVM causes false positives. macOS can block preloading; do not weaken host security for it.
- Before you claim that JNI fuzzing works, check native coverage and one known native report.

## Build Jazzer

Only if release artifacts are not enough. Use a checkout of `v0.30.0`, Bazelisk, and Clang 9+ or full Xcode; GCC is untested upstream.

```bash
bazel run //:jazzer -- --help
bazel build //:jazzer_release
bazel test //...
```

The release build writes `bazel-bin/jazzer_release.tar.gz`. The default filters exclude tests tagged `dangerous`; run those only with permission and in an isolated environment without access to real files or networks.

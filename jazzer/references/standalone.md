# Standalone fuzzing and replay

Sources: [v0.30.0 release](https://github.com/CodeIntelligenceTesting/jazzer/releases/tag/v0.30.0), [advanced options](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/docs/advanced.md), [libFuzzer](https://llvm.org/docs/LibFuzzer.html). If the docs and `jazzer --help` differ, trust the binary.

## Install

Verify the digest of the release archive. For v0.30.0, `jazzer-linux-x86-64.tar.gz` has SHA-256 `6eeaf0026d75599b07527d93b576593ce847cfca8b337a579971a5a9cdf792d0`; other archives have their own. Keep `jazzer` next to `jazzer_standalone.jar`, and point `JAVA_HOME` to a full JDK. The probe used JDK 21 with Java 17 bytecode.

## Run

Copy `assets/Base64Target.java` to a disposable directory and set `JAZZER_DIR` to the extracted release:

```bash
mkdir -p classes corpus artifacts reproducers
javac --release 17 -cp "$JAZZER_DIR/jazzer_standalone.jar" \
  -d classes Base64Target.java
"$JAZZER_DIR/jazzer" --cp=classes --target_class=example.Base64Target \
  '--instrumentation_includes=example.**' \
  --reproducer_path=reproducers \
  -runs=10000 -max_total_time=30 -max_len=4096 \
  -artifact_prefix=artifacts/ corpus
```

- The entry point is `public static void fuzzerTestOneInput(...)`; in Kotlin it needs `@JvmStatic`. `fuzzerInitialize` and `fuzzerTearDown` are optional and run once, not per input.
- Jazzer options use two dashes and underscores (`--target_class`). libFuzzer options use one dash (`-runs`, `-dict`, `-use_value_profile`).
- New inputs go to the **first** corpus directory.
- Include the packages of the implementation in `--instrumentation_includes`, not only the target's. JDK classes are excluded by default.
- `--cp` uses `:` on POSIX and `;` on Windows. The README's `java -cp` example with semicolons does not work on POSIX.
- `--jvm_args` overrides `JAVA_OPTS`. Use `-XX:-OmitStackTraceInFastThrow` to keep stack traces.

## Replay and minimize

Pass the file as the only positional argument, with the same target and configuration:

```bash
"$JAZZER_DIR/jazzer" --cp=classes --target_class=example.Target \
  '--instrumentation_includes=example.**' artifacts/crash-HASH
"$JAZZER_DIR/jazzer" --cp=classes --target_class=example.Target \
  -minimize_crash=1 -exact_artifact_path=artifacts/minimized \
  -max_total_time=30 artifacts/crash-HASH
```

- Check that the minimized input still causes the same defect, not just any exception. Keep the original.
- The Java reproducer is named `Crash_<sha1>.java`, although some documentation says `Crash-<sha1>.java`. Use the path in the log. It may need Jazzer API classes, and detector findings may not fail without instrumentation.
- Provider inputs are a byte stream and typed inputs are serialized. Do not edit them as text.

## Corpus

- `-merge=1 new-corpus old-corpus` copies only inputs that add coverage.
- `-runs=0 corpus` runs the saved inputs without mutation.
- `-fork=N`, or `-jobs=N` with `-workers=N`, runs in parallel. Give each campaign its own artifact directory.
- Take a snapshot before you run the inventory script on a corpus that is still being written.
- A timeout or out-of-memory report can be a real algorithmic defect. Reproduce it before you raise the limits.

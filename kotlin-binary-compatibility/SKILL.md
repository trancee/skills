---
name: kotlin-binary-compatibility
description: "Validates Kotlin ABI. Use for checkKotlinAbi, updateKotlinAbi, apiCheck, apiDump, API filters, KMP target coverage, published artifacts, and migration. Not for source or runtime compatibility."
compatibility: "Kotlin library with a supported Gradle/Kotlin/JDK tuple for the chosen validator; Python 3.11+ for the inspector."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlinlang.org/docs/gradle-binary-compatibility-validation.html"
  sourceVersion: "Kotlin 2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e; binary-compatibility-validator 0.18.2@534b4eb256fdf5625ab1047d3091670308c84f04 (2026-09-02)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:24:21+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Kotlin binary compatibility

## Purpose

Enable Kotlin ABI validation, review dump changes, manage public API filters and target coverage, or migrate `binary-compatibility-validator` to KGP. Route build alignment to `kotlin-gradle`; source compatibility, runtime behavior, and Java-only API tooling are out of scope.

## Prerequisites

Identify library modules, Kotlin/Gradle/AGP/JDK versions, JVM/Android/KLib targets, final publications/transforms, current dumps, CI tasks, and release policy. Built-in KGP validation requires `ExperimentalAbiValidation` opt-in. Legacy 0.18.2 requires Gradle 6.1.1+ and Kotlin 1.6.20+; verify its build JDK separately.

## Limitations

Dumps detect changes, not runtime behavior or release-version decisions. Inferred/retained ABI for an unsupported target does not verify the binary. Built-in `MAVEN_PUBLICATIONS` requires `maven-publish` and does not validate Android publications through this JAR-based path.

## Step 1: Select the validator

1. READ the [KGP ABI guide](https://kotlinlang.org/docs/gradle-binary-compatibility-validation.html), version-matched KGP API, and legacy [validator repository](https://github.com/Kotlin/binary-compatibility-validator) before changing configuration.
2. SELECT built-in validation for new adoption only when experimental DSL/dump stability is acceptable. Preserve the maintenance-mode legacy plugin for existing builds unless migration is requested.

## Step 2: Inspect configuration and dumps

Use the [inspector](#scripts) to locate validator modes, versions, filters, dump files, publication source, unsupported-target settings, and bypasses. Resolve version-catalog and convention-plugin indirection, then query the owning module's wrapper tasks.

Completion: inspector evidence, Gradle task graph, and committed dump layout agree.

## Step 3: Define the ABI contract

1. DEFINE which published binaries and variants consumers link against.
2. DEFINE effectively public declarations, filters, annotations, generated API, and whether compatible additions require explicit baseline review.
3. DEFINE host completeness: inferred unsupported-target declarations or strict failure.
4. DEFINE whether compilation outputs or final Maven publications are authoritative.
5. DEFINE dump ownership, review approvers, CI check, and release-version response for accepted incompatibility.

Completion: every included/excluded declaration and target has a release-policy rationale.

## Step 4: Configure the selected validator

- Built-in KGP ABI validation -> READ `references/kgp-built-in.md`.
- Legacy `binary-compatibility-validator` -> READ `references/legacy-validator.md`.
- ABI diff classification -> READ `references/abi-review.md`.
- KMP hosts or transformed publications -> READ `references/multiplatform-publication.md`.
- Legacy-to-built-in cutover -> READ `references/migration.md`.

REUSE the repository's Kotlin plugin declaration, version catalog, convention plugin, and module ownership. Built-in validation is configured per module; legacy root application configures subprojects.

Completion: the chosen check/update tasks exist only for intended modules and are wired into `check`.

## Step 5: Establish or verify the baseline

1. If reference dumps exist, RUN `./gradlew :library:checkKotlinAbi` for built-in or `./gradlew :library:apiCheck` for legacy, substituting the discovered module and task path. Preserve the result before edits.
2. If adopting validation, RUN `updateKotlinAbi` or `apiDump` for the selected validator, then inspect the entire generated ABI. Run update and check in separate Gradle invocations.
3. REMOVE accidental implementation/generated/internal declarations through source visibility or narrow filters; do not filter surprising API without understanding why it is public.
4. COMMIT reference dumps with the configuration that generated them.
5. RUN check again from a clean generated-output state.

Completion: checked-in dumps represent the intentionally supported binary API and check passes unchanged code.

## Step 6: Review an API change

1. RUN the check task; capture the exact dump diff.
2. MAP every changed line to its source declaration and published binary/target.
3. CLASSIFY removals and descriptor/access/inheritance changes with `references/abi-review.md`.
4. FIX unintended breakage in source. For intentional incompatible change, require the repository's version/deprecation/migration approval before baseline update.
5. For a compatible addition, still review exposure and opt-in status before accepting the dump.
6. RUN the update/dump task only after classification; inspect the resulting diff again.

Example: changing a JVM method `fun parse(id: Int): String` to take `Long` replaces its descriptor:

```diff
- parse(I)Ljava/lang/String;
+ parse(J)Ljava/lang/String;
```

An existing caller still links to the old descriptor; recompiling a source call with an integer literal can succeed without proving binary compatibility.

Completion: every dump line is expected, classified, and tied to an approved source/API decision.

## Step 7: Configure filters safely

1. EXPRESS public API through source visibility first.
2. USE exclusions for effectively internal declarations that must remain JVM-public; use BINARY/RUNTIME-retained marker annotations where appropriate.
3. USE inclusions only for a deliberate allowlist; a declaration must pass all inclusion/exclusion logic.
4. SEED one excluded and one included declaration; verify exact dump membership.
5. REVIEW filter broadening as an API-policy change because it can hide breakage.

Completion: filter tests prove the exact public boundary without masking unrelated declarations.

## Step 8: Validate multiplatform and published artifacts

1. RUN checks on hosts that compile every supported target before release.
2. If unsupported-target inference is accepted, inspect inferred sections and refresh on a fully capable host. If completeness is mandatory, configure strict failure instead.
3. For post-processed JVM JARs, validate the final publication/artifact rather than pre-transform classes.
4. Keep platform dump identities and root project names stable.
5. Confirm the selected binary source covers each released variant, including Android; record any gaps before release.

Completion: each released target is validated from an authoritative host/artifact or explicitly marked unverified.

## Step 9: Migrate validators

1. READ `references/migration.md`; inventory legacy tasks, filters, dump directory, KLib settings, custom input JAR, CI, and consumers.
2. ADD built-in validation per intended module without deleting the legacy baseline.
3. GENERATE built-in dumps and compare public declarations/targets against legacy dumps.
4. PORT filters and host/publication policy; explain non-equivalent output.
5. SWITCH CI and `check` wiring only after seeded compatible/incompatible changes behave as expected.
6. REMOVE the legacy plugin/config/tasks and obsolete dumps in one clean cutover.

Completion: one validator and one authoritative dump set remain; CI detects the same intended breakages.

## Step 10: Verify and report

1. RUN unchanged check -> pass.
2. REMOVE or change the descriptor of one public member -> check fails with expected dump diff.
3. RESTORE it -> check passes.
4. ADD one intended public declaration -> check detects the addition; review and update; check passes.
5. VERIFY `check` invokes ABI validation and no disable/skip path bypasses CI.
6. VERIFY dumps are deterministic after a second update and contain only intended targets.
7. COPY `assets/validation-report.md`; fill exact validator/version/tasks/modules/dumps/filters/host/artifact source/diff classifications/results/limitations.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate validator settings and reference dumps before enablement or migration. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

- Check task missing -> verify Kotlin/legacy plugin application, module ownership, experimental opt-in, and full task path.
- Check passes after a seeded break -> inspect `enabled`/`validationDisabled`, `check` wiring, filters, target support, dump directory, and selected variant.
- Dump changes on unchanged source -> compare Kotlin/compiler/plugin/host/target/root-project versions before updating baseline.
- Update and check fail with Gradle implicit-dependency validation -> run update and check as separate Gradle invocations.
- Legacy validator reports `Unsupported class file major version 69` -> select a supported Gradle runtime. Historical 0.18.1 checks passed on JDK 21; verify 0.18.2 on the selected runtime rather than inheriting that proof.
- Unsupported Apple target differs by host -> regenerate on a capable host or select/document strict versus inferred policy.
- Published JAR differs from dump -> select Maven publications or the legacy task's final input JAR where supported.
- Migration produces unrelated churn -> keep both baselines, compare declaration-by-declaration, and delay cutover; never accept wholesale replacement without review.

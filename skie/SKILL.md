---
name: skie
description: "Use for Touchlab SKIE setup, migration, Flow/suspend and enum/sealed Swift APIs, defaults, feature flags, analytics, or build failures. Don't use for Apple interop without SKIE."
compatibility: "Gradle Kotlin Multiplatform with Apple framework targets; macOS and Xcode for Swift verification; Python 3.11+ for the inspector."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "native-interop"
  source: "https://skie.touchlab.co/intro"
  sourceVersion: "SKIE 0.10.16@25bb2b91489303c0a93aac42c421791cc892ef93; Kotlin 2.4.21 support confirmed by released changelog"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T13:07:08+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# SKIE

## Purpose

Install, configure, or migrate SKIE-generated Swift APIs and diagnose SKIE build/runtime failures. Route Kotlin/Native frameworks, CocoaPods, or Swift export without SKIE to `kotlin-native-apple-interop`; route non-Apple target design to `kotlin-multiplatform`. Swift-only work is out of scope.

## Prerequisites

Identify the Apple framework-producing module and link task, Apple targets, framework/XCFramework path, Swift consumer, distribution method, and Kotlin/Swift/Xcode/SKIE versions. Require Swift ≥5.8 and Xcode ≥14.3 plus an exact supported version tuple; never bypass SKIE's compatibility checks. SKIE 0.10.15 adds Kotlin 2.4.20 support; [0.10.16](https://skie.touchlab.co/changelog/0.10.16) adds Kotlin 2.4.21, not confirmed 2.5.0 support. Retain a confirmed Kotlin pin until a release supports the requested version.

## Limitations

Apply SKIE only to framework-producing modules; it also transforms declarations from exported dependencies. Use the actual generated Swift interface, not guessed names. Without macOS/Xcode, report static inspection only; Apple linking and Swift behavior remain unverified.

## 1. Refresh guidance

1. READ [Installation](https://skie.touchlab.co/Installation), the [changelog](https://skie.touchlab.co/category/changelog), and the relevant feature page before version/configuration edits. Metadata records an authoring snapshot.
2. Existing project -> READ [migration](https://skie.touchlab.co/migration) and `references/migration-troubleshooting.md` before applying the plugin.

## 2. Inspect

Use the [inspector](#available-scripts) to locate `framework`/CocoaPods declarations, plugin and annotations versions, repositories, SKIE configuration, and Swift sources/tests. Resolve catalog aliases and convention plugins before choosing where to edit.

## 3. Establish baseline

Existing project:
1. BUILD current framework/XCFramework with wrapper.
2. COMPILE+test Swift consumer.
3. SNAPSHOT exported Swift API or compile diagnostics; inventory manual Flow/async wrappers, enum/sealed switches, casts, renamed calls.
4. SELECT incremental feature scope. Avoid all-at-once migration for large/multi-team consumers.

New project: keep SKIE defaults unless a verified requirement differs.

## 4. Install

1. Add current plugin in framework module only:
   ```kotlin
   plugins {
       id("co.touchlab.skie") version "<SKIE_VERSION>"
   }
   ```
2. If unresolved, ensure `pluginManagement.repositories` includes `mavenCentral()`; preserve existing `google()`/`gradlePluginPortal()` policy.
3. RUN the module's framework link task with the wrapper (for example `./gradlew :shared:linkDebugFrameworkIosSimulatorArm64` for that module and target). SKIE manages generated/runtime artifacts; do not add undocumented dependencies.

## 5. Configure

READ `references/install-config.md`.

- global Gradle rules establish defaults; `group("fq.name.prefix")` matches prefixes; last matching value wins
- annotations override Gradle rules unless matching group uses `overridesAnnotations=true`
- dependency/external declarations require Gradle rules; owned source may use annotations
- annotations require `co.touchlab.skie:configuration-annotations:<SKIE_VERSION>` in relevant source set
- existing migration: disable broad feature, then enable narrow packages/declarations
- analytics choice explicit: default upload, `disableUpload`, or `enabled=false`
- distributable binary framework -> `skie.build.produceDistributableFramework()`

## 6. Migrate Swift API

READ `references/interop.md` for selected features.

- enums: generated Swift enum; original Kotlin enum=`__Type`; fix case names/default switches/generic/interface boundaries
- sealed: use `onEnum(of:)`; handle `.else` for hidden children
- suspend: generated Swift `async`; two-way cancellation; generic receiver=`skie(value)`; override original `__method`; audit thread assumptions
- Flow: generated `AsyncSequence`; remove manual bridges/casts; test cancellation; follow unsupported-conversion rules
- global/interface extensions/overloads: update generated Swift call names
- default arguments: disabled by default; deprecated implementation; enable only selected declarations after size/cache review

## 7. Verify

1. RUN affected framework link task; then all Apple framework/XCFramework tasks changed by shared config.
2. Inspect produced framework Swift interface/generated Swift.
3. Compile+test actual Swift consumer.
4. Test selected boundaries:
   - enum/sealed exhaustive switches and conversions
   - suspend result/error/cancel/background-thread behavior
   - Flow elements/generic types/cancel/error/conversion limitations
   - exported dependency and cinterop declarations
   - static/dynamic/distributable framework import on intended machine
5. Compare API snapshot and binary distribution expectations.

## 8. Report

Copy `assets/integration-report.md`; record versions, module, tasks, artifacts, configuration, changed Swift APIs, tests, and unverified targets. Remove disposable artifacts.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find SKIE placement and version signals without running Gradle. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

Read `references/migration-troubleshooting.md`; fix the first failure: plugin resolution → Kotlin compatibility → framework link → Swift compile → runtime semantics.

- Unsupported Kotlin/SKIE/Swift tuple → restore a documented compatible tuple.
- Artifact 404 or `ClassNotFoundException` after a release → rerun the link task with `--refresh-dependencies` to rule out stale local metadata; follow the upstream cache guidance if it persists.
- Existing Swift source breaks → check the generated signature and stage feature adoption rather than rewriting the Kotlin API.
- Unknown cinterop framework → configure its exact framework name or use the original Kotlin declaration.

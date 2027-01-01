---
name: skie
description: "Use for Touchlab SKIE setup, migration, Flow/suspend and enum/sealed Swift APIs, defaults, feature flags, analytics, or build failures. Don't use for Apple interop without SKIE."
compatibility: "Gradle Kotlin Multiplatform with Apple framework targets; macOS and Xcode for Swift verification; Python 3.11+ for the inspector."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "native-interop"
  source: "https://skie.touchlab.co/intro"
  sourceVersion: "SKIE 0.10.17@573bcae6e006df58db8e122df95027b1bc173961 (2026-12-28); adds Kotlin 2.5.0 support"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T13:07:08+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:31+01:00"
---

# SKIE

## Purpose

Install, configure or migrate SKIE-generated Swift APIs and diagnose SKIE build or runtime failures. Use `kotlin-native-apple-interop` for frameworks, CocoaPods or Swift export without SKIE, and `kotlin-multiplatform` for target design.

## Prerequisites

Swift 5.8+, Xcode 14.3+ and a Kotlin version that the chosen SKIE release supports.

| SKIE | Adds Kotlin |
| --- | --- |
| [0.10.17](https://skie.touchlab.co/changelog/0.10.17) | 2.5.0 |
| [0.10.16](https://skie.touchlab.co/changelog/0.10.16) | 2.4.21 |
| [0.10.15](https://skie.touchlab.co/changelog/0.10.15) | 2.4.20 |

For a newer Kotlin version, check the [changelog](https://skie.touchlab.co/category/changelog). If no release supports it, keep the older Kotlin. Do not bypass the compatibility check.

## Limitations

SKIE also changes declarations from exported dependencies. Without macOS and Xcode you can only inspect the configuration; linking and Swift behavior stay unverified.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find SKIE placement and version signals without running Gradle. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |

## Install

Apply the plugin only in the module that produces the Apple framework. It is published on Maven Central, so `pluginManagement.repositories` needs `mavenCentral()`.

```kotlin
plugins {
    id("co.touchlab.skie") version "0.10.17"
}
```

Then link one framework:

```bash
./gradlew :shared:linkDebugFrameworkIosSimulatorArm64
```

Read [configuration](references/install-config.md) for feature switches, rule precedence, analytics and distribution. Two defaults often need a decision:

- Analytics upload is on.
- The framework is not distributable. If it is used on another machine, call `produceDistributableFramework()`.

## Migrate an existing Swift consumer

Kotlin source normally stays valid, but the Swift API changes. For a large consumer, switch the broad features off first and enable one package at a time. Compile and test the Swift code after each step, and remove manual Flow or async wrappers only when the generated API replaces them.

Read [Swift API changes](references/interop.md) for the affected feature. Take names from the generated Swift interface instead of guessing.

Test on the Swift side: cancellation of suspend and Flow calls, errors, and code that assumed the main thread.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| Artifact 404 or `ClassNotFoundException` just after a release | Stale metadata; run the link task with `--refresh-dependencies` |
| Foundation symbol missing in Swift | Add `import Foundation` next to the framework import |
| `__SkieUnknownCInteropFrameworkErrorType` | Set `ClassInterop.CInteropFrameworkName("Framework")` for that name prefix, or call the original Kotlin declaration |
| `__SkieLambdaErrorType` | A lambda used as a generic type argument is not supported; change the signature or use the original function |
| Unreachable `default` or unknown enum case | Use the generated case names and remove `default` |
| Suspend member of a generic class is missing | Call `skie(instance).method()` |
| Swift override of a suspend function is not accepted | Override `__method` |
| Flow cast crash, `Expected ... found Kotlin_kobjcc0` | Use the SKIE conversion constructor instead of `as` or `is` |
| Works locally, fails on another machine | Enable `produceDistributableFramework()` and rebuild |

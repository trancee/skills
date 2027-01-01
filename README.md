# Agent Skills

Reusable skills for AI coding agents. Each skill packages what a strong model gets wrong or can't know by itself: version-specific facts, silent traps, primary sources, and tested helper scripts.

The repository uses the Agent Skills layout understood by Oh My Pi and compatible skill loaders. Each skill lives in a directory with a `SKILL.md` file. A skill can also include `assets/`, `references/`, and `scripts/`.

## Available skills

### Agent tooling

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`agent-skills-standard`](agent-skills-standard/) | 2,403 | 98.8 (A) | Audit new and updated Agent Skills packages, gate skill repository commits, migrate catalogs, and add standards-compatible discovery and activation to agent clients. |
| [`omp-skill-hardener`](omp-skill-hardener/) | 3,233 | 98.8 (A) | Mine repeated failures from OMP sessions, turn them into approved skill or `AGENTS.md` changes, and test the new rules. |

### Cryptography

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`aws-lc`](aws-lc/) | 10,804 | 95.0 (A) | Build, integrate, port, test, and troubleshoot AWS-LC libcrypto/libssl, OpenSSL 3 providers, target toolchains, and FIPS build/approval boundaries. |
| [`csidh-ctidh`](csidh-ctidh/) | 3,712 | 98.8 (A) | Design, integrate, implement, review, and test CSIDH-family isogeny group actions, NIKE protocols, and hardware golden models. |
| [`falcon-fn-dsa`](falcon-fn-dsa/) | 3,775 | 97.2 (A) | Implement, integrate, test, and audit Falcon signatures and provisional FN-DSA using the active c-fn-dsa reference. |
| [`libacvp-json-kotlin`](libacvp-json-kotlin/) | 4,378 | 98.8 (A) | Model, parse, validate, and test libacvp and ACVP JSON artifacts in Kotlin. |
| [`nist-cavp`](nist-cavp/) | 3,215 | 98.8 (A) | Find, download, parse, and integrate NIST CAVP archives and ACVP vector sets for cryptographic primitives and components. |
| [`noise-protocol`](noise-protocol/) | 3,049 | 98.8 (A) | Design, integrate, test, and review Noise handshakes, protocol suites, transport states, and key lifecycles. |
| [`ristretto255`](ristretto255/) | 2,990 | 98.8 (A) | Implement, integrate, and review ristretto255, including canonical encoding, hash-to-group, scalars, constant-time operations, protocol use, and RFC vectors. |
| [`wycheproof`](wycheproof/) | 1,655 | 97.0 (A) | Integrate and audit current Project Wycheproof vectors against cryptographic implementations, schemas, and result semantics. |

### Formal methods

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`bend`](bend/) | 5,902 | 96.2 (A) | Install and develop Bend 2 programs, preserve and prove LAWS.bend contracts with BendTT, and validate native/JavaScript execution, parallelism, and foreign effects. |
| [`lean`](lean/) | 3,469 | 96.2 (A) | Install and use Lean 4, manage elan/Lake projects, write programs and proofs, integrate Mathlib, and validate theorem axioms and trust boundaries. |
| [`maude`](maude/) | 6,758 | 98.8 (A) | Install, model, execute, and analyze Maude rewriting-logic specifications with search, LTL checking, strategies, symbolic narrowing, reflection, and SMT prerequisites. |
| [`tamarin-prover`](tamarin-prover/) | 2,027 | 98.8 (A) | Install and use Tamarin Prover to model, prove, inspect, and troubleshoot symbolic security protocol properties. |
| [`verus`](verus/) | 3,854 | 98.8 (A) | Verify Rust with Verus contracts, invariants, and Cargo; use Vermilion for Lean proofs or Charon/Aeneas for functional translation. |

### Android & Compose

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`android-debug-bridge`](android-debug-bridge/) | 2,354 | 96.2 (A) | Install, configure, use, and troubleshoot adb device targeting, USB/Wi-Fi transports, shell commands, apps, files, ports, and diagnostics. |
| [`compose-multiplatform`](compose-multiplatform/) | 1,898 | 98.8 (A) | Design, implement, test, and ship shared Compose UI across Android, iOS, desktop, and web. |

### Bluetooth

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`android-ble`](android-ble/) | 3,740 | 95.5 (A) | Implement, migrate, and troubleshoot Android BLE scanning, advertising, connections, and pairing; owns Bluetooth permissions, background rules, and Android 17 changes. |
| [`android-ble-gatt-queue`](android-ble-gatt-queue/) | 2,069 | 97.0 (A) | Implement, review, test, and debug coroutine-serialized Android GATT client operations, callbacks, cancellation, and timeout reset. |
| [`android-ble-gatt-server`](android-ble-gatt-server/) | 2,242 | 97.0 (A) | Implement, review, test, and troubleshoot Android local GATT databases, ATT requests, prepared writes, subscriptions, and updates. |
| [`android-ble-gatt-status`](android-ble-gatt-status/) | 1,958 | 97.0 (A) | Diagnose, mitigate, and test Android GATT connection/status failures, including opaque legacy status 133. |
| [`android-bluetooth-sockets`](android-bluetooth-sockets/) | 1,533 | 97.0 (A) | Implement, review, test, and troubleshoot Android RFCOMM and LE CoC socket clients, servers, streams, and lifecycle. |
| [`ble-protocol-stack`](ble-protocol-stack/) | 2,429 | 97.0 (A) | Design, validate, and troubleshoot BLE GAP, GATT, ATT, L2CAP schemas, procedures, caching, and channels. |
| [`ble-throughput`](ble-throughput/) | 1,690 | 97.0 (A) | Measure, model, diagnose, and optimize BLE throughput across PHY, Link Layer, ATT/GATT, mobile, and application queues. |
| [`corebluetooth`](corebluetooth/) | 1,923 | 97.0 (A) | Implement, review, test, and troubleshoot Apple Core Bluetooth central/peripheral apps, lifecycle, data flow, and restoration. |

### Build & delivery

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`act`](act/) | 2,834 | 96.2 (A) | Install, configure, run, and troubleshoot local GitHub Actions with nektos act; select events, jobs, matrices, runner images, and safe credentials while tracking GitHub parity gaps. |
| [`ios-device-support`](ios-device-support/) | 2,030 | 98.8 (A) | Find legacy iPhone DeviceSupport files across filsv and iGhibli using exact iOS/build metadata; distinguish missing images, dropped Xcode support, and modern personalized images. |
| [`kotlin-gradle`](kotlin-gradle/) | 2,177 | 98.8 (A) | Configure, migrate, optimize, and troubleshoot Kotlin Gradle builds, toolchains, compiler options, and caches. |
| [`macos-runner`](macos-runner/) | 2,426 | 98.8 (A) | Set up, harden, and troubleshoot self-hosted macOS GitHub Actions runners; verify launchd, trusted job routing, and Xcode from a smoke workflow. |
| [`maven-central-publishing`](maven-central-publishing/) | 4,018 | 97.2 (A) | Register, configure, validate, publish, and troubleshoot releases through the Sonatype Central Portal. |
| [`remote-xcode-signing`](remote-xcode-signing/) | 5,715 | 98.5 (A) | Build, sign, archive, and export iOS apps on remote Macs over SSH; configure keychain access and evaluate Xcode MCP orchestration. |
| [`xtool`](xtool/) | 2,087 | 100.0 (A) | Install, configure, use, and troubleshoot xtool for SwiftPM-driven iOS development and device deployment. |

### Kotlin & Multiplatform

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`gobley`](gobley/) | 7,475 | 100.0 (A) | Embed Rust in Kotlin Multiplatform with Gobley; generate UniFFI bindings, package native libraries, and diagnose interop builds and lifetimes. |
| [`kotlin-api-reference`](kotlin-api-reference/) | 1,460 | 96.2 (A) | Find and verify versioned, platform-specific Kotlin ecosystem API declarations and source. |
| [`kotlin-coroutines`](kotlin-coroutines/) | 1,325 | 97.0 (A) | Look up kotlinx.coroutines version changes, cancellation and channel traps, and virtual-time test behavior. |
| [`kotlin-multiplatform`](kotlin-multiplatform/) | 1,908 | 98.8 (A) | Design, configure, migrate, test, publish, and troubleshoot Kotlin Multiplatform targets, source sets, hierarchies, and variants. |
| [`kotlin-native-apple-interop`](kotlin-native-apple-interop/) | 2,418 | 98.8 (A) | Configure, export, import, and troubleshoot Kotlin/Native interoperability with Swift, Objective-C, and Apple frameworks. |
| [`kotlinpoet`](kotlinpoet/) | 1,580 | 98.8 (A) | Generate, review, test, and troubleshoot deterministic Kotlin source with Square KotlinPoet. |
| [`kotlinx-serialization`](kotlinx-serialization/) | 1,332 | 98.8 (A) | Look up kotlinx.serialization version changes and wire-format traps when configuring or evolving schemas. |
| [`ksp`](ksp/) | 2,850 | 96.2 (A) | Configure, author, test, migrate, and troubleshoot Kotlin Symbol Processing consumers and processors. |
| [`skie`](skie/) | 2,307 | 97.5 (A) | Install, migrate, configure, and troubleshoot Touchlab SKIE for Kotlin Multiplatform Swift interop. |
| [`ubique-uniffi`](ubique-uniffi/) | 8,678 | 100.0 (A) | Integrate Rust with Kotlin Multiplatform using OxiKT (formerly Ubique UniFFI); generate bindings, share types across modules, and package target binaries. |

### Testing & code quality

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`detekt`](detekt/) | 2,492 | 100.0 (A) | Configure, run, migrate, and troubleshoot detekt static analysis for Kotlin projects. |
| [`jazzer`](jazzer/) | 5,304 | 100.0 (A) | Integrate and run coverage-guided JVM fuzzing with JUnit or standalone targets, structured mutation, corpus management, and reproducible finding triage. |
| [`kotlin-binary-compatibility`](kotlin-binary-compatibility/) | 3,228 | 100.0 (A) | Configure, run, migrate, and review Kotlin ABI validation with built-in KGP or the legacy validator. |
| [`kotlin-power-assert`](kotlin-power-assert/) | 2,200 | 100.0 (A) | Configure, use, debug, and expose Kotlin Power-assert diagnostics, transformed functions, and assertion APIs. |
| [`kotlinx-benchmark`](kotlinx-benchmark/) | 2,283 | 100.0 (A) | Configure, run, compare, and troubleshoot multiplatform Kotlin microbenchmarks with kotlinx-benchmark. |
| [`kover`](kover/) | 2,054 | 100.0 (A) | Configure, verify, aggregate, and troubleshoot Kotlinx Kover JVM coverage for Kotlin projects. |
| [`lincheck`](lincheck/) | 2,318 | 100.0 (A) | Design, run, interpret, and troubleshoot JVM concurrency tests with Lincheck model checking and stress strategies. |
| [`miri`](miri/) | 3,731 | 97.5 (A) | Install, run, and troubleshoot Miri for Rust undefined-behavior detection, pointer provenance, aliasing, races, cross-target tests, and CI with explicit coverage limits. |
| [`mobile-power-profiling`](mobile-power-profiling/) | 3,266 | 98.8 (A) | Profile iOS/iPadOS and Android app power use, capture device traces, and compare controlled before/after measurements with explicit attribution limits. |
| [`perfetto`](perfetto/) | 5,571 | 98.8 (A) | Record Android/Linux traces, instrument applications, and analyze performance with Perfetto UI, Trace Processor, and PerfettoSQL. |
| [`robolectric`](robolectric/) | 5,513 | 98.8 (A) | Configure and test Android JVM behavior with Robolectric: resources, lifecycle, loopers, SDK matrices, AndroidX, shadows, native graphics, and CI. |
| [`spotless`](spotless/) | 3,194 | 98.8 (A) | Configure, apply, verify, migrate, and troubleshoot Spotless formatting for Gradle and Maven projects. |

### Documentation

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`diataxis`](diataxis/) | 837 | 97.0 (A) | Choose the right form for a documentation page, split pages that serve two needs, and check local links. |
| [`dokka`](dokka/) | 3,325 | 98.8 (A) | Configure, generate, publish, migrate, and troubleshoot Dokka API documentation for Kotlin and mixed Java projects. |
| [`zensical`](zensical/) | 3,979 | 98.8 (A) | Install, configure, preview, build, and troubleshoot Zensical documentation sites; migrate MkDocs/Material and prepare static publishing. |

Open a skill's `SKILL.md` for its full procedure and source material.

Context tokens use `tiktoken>=0.14` with the GPT-5.6-compatible `o200k_base` encoding. Each value is the sum of `SKILL.md` and direct files under `assets/` and `references/`; scripts and license files are excluded. Resources load only when needed, so the table is a packaged-context upper bound rather than the cost of every activation.

**Tier 1 quality** is SkillEvaluator 1.5.0’s static score out of 100 and its letter grade, using the packaged rubric. It measures correctness, discoverability, reliability, and efficiency. It is separate from Tier 1’s security and overall verdicts, and does not measure live agent behavior. The rubric deducts points for short skill names; the catalog keeps published names stable. See [Refresh catalog metrics](#refresh-catalog-metrics) to reproduce the scores and token counts.

Each skill has one primary task category, recorded in `metadata.category` and reflected in the catalog above. Categorize by the workflow rather than its implementation language. Categories do not affect skill invocation; names and skill directories remain unchanged at the repository root.

## Do strong models still need these skills?

Mostly not for general knowledge. In January 2027, every skill except three unused ones was tested with Claude Opus 5.6: the same questions, answered with and without the skill. Opus 5.6 already met 96% of the criteria without any skill, so the catalog was cut down to what a model can't reliably know.

| 57 remaining skills | No skill | With skill |
| --- | ---: | ---: |
| Criteria met, `dev` questions | 270 of 285 | 281 of 285 |
| Criteria met, `holdout` questions | 275 of 283 | 278 of 283 |
| AI credits for the answers | 1,352 | 1,435 |

- **Repeated gains:** `gobley`, `kotlin-binary-compatibility`, `kotlin-power-assert`, `ristretto255`, and `verus` scored higher with the skill in two separate runs. They cover recent or niche behavior that the model gets wrong.
- **No clear gain:** most other skills made no measurable difference. They stay for what this test can't show: helper scripts, pinned sources, and possible help for smaller models. If you only use Opus 5.6 and don't need those, you can skip them.
- **Trimming:** general advice and repetition were removed, and outdated facts corrected. The 57 skills now hold 46% fewer tokens.

Read these numbers with care. Each result is one run, so a one-point difference means little. Editors could see the `dev` questions but not the `holdout` ones, so the `holdout` row is the fairer one. Answers had no shell or project, so scripts and multi-step work were not tested. See the [results per skill](evals/RESULTS.md) and [how the evals work](evals/README.md).

### Skills that were removed

| Skill | Reason |
| --- | --- |
| `kotlin-development` | Full marks with and without it. The focused Kotlin skills cover the rest. |
| `arrange-act-assert` | Full marks with and without it. |
| `gherkin` | Full marks with and without it. |
| `android-material3-compose` | General knowledge, and unused by the maintainer. Not tested. |
| `android-ble-inspector` | An app recipe rather than missing knowledge, and unused. Not tested. The other Android BLE skills remain. |
| `terminal-diagrams` | General knowledge, and unused by the maintainer. Not tested. |

Deleting a skill here doesn't uninstall your copy. Remove it yourself, adding `--global` if you installed it globally:

```bash
npx skills remove gherkin
```

## Install

The [skills CLI](https://github.com/vercel-labs/skills) requires Node.js and `npx`.

List the skills in this repository before installing them:

```bash
npx skills add trancee/skills --list
```

Install skills for the current project:

```bash
npx skills add trancee/skills
```

The CLI detects supported agents and prompts you to choose the skills and target agents. Project installation is the default.

To install one skill, pass its name:

```bash
npx skills add trancee/skills --skill kotlin-gradle
```

To make the selected skills available across projects, use global scope:

```bash
npx skills add trancee/skills --global
```

Install only the skills a project needs, and keep global installs to the few you use everywhere. Agents have limited room for skill descriptions, and this whole catalog exceeds it. According to SkillEvaluator's harness profiles, Claude Code and Codex shorten the descriptions, and Copilot CLI shows full descriptions for only the first 32 skills. A skill whose description is cut is less likely to be picked.

Review each skill before installing it. Skills can direct an agent to edit files, run commands, or access the network.

## Use

Skills with a `description` can be selected automatically when a request matches their scope. You can also invoke one explicitly by name:

```text
Use the nist-cavp skill to add AES-GCM vectors to this test suite.
```

The agent should read `SKILL.md` before acting, and follow relative references from the skill directory. Explicit project instructions and user requirements still take precedence.

### Run bundled helpers in Finn

The shell examples work without Finn. When [Finn code mode](https://www.agentica-lang.com/agc-agent/tools/index.md#code-mode) exposes both `run_script` and `bash`, pass the same command to `bash(command=...)` as the Python code. For example, from this repository's root, call `run_script` with:

```json
{"code":"bash(command='cd ble-throughput && python3 scripts/calculate.py --phy 2m --att-mtu 247 --ll-payload-octets 251 --connection-interval-ms 15 --event-duration-ms 7.5 --packets-per-event 6 --operation notification --json')"}
```

For installed skills, use their actual package paths and each example's required working directory. Replace input placeholders before running. The nested `bash` call follows [Finn's usual permission rules](https://www.agentica-lang.com/agc-agent/security/index.md); it runs on the host, not inside the Python sandbox. If code mode is unavailable, use the direct shell example where permitted. Do not retry denied calls through another tool.

## Update

Update installed skills and choose the scope when prompted:

```bash
npx skills update
```

Select project scope, global scope, or one named skill directly:

```bash
npx skills update --project
npx skills update --global
npx skills update kotlin-gradle
```

## Repository layout

```text
skills/
├── README.md
├── AGENTS.md          # how to keep this catalog current
├── evals/             # with/without-skill tests and results
├── <skill-name>/
│   ├── SKILL.md
│   ├── assets/        # optional fixtures and templates
│   ├── references/    # optional detailed guidance
│   └── scripts/       # optional executable helpers
└── ...
```

A skill's frontmatter provides its discovery contract:

```yaml
---
name: example-skill
description: Perform a specific workflow when its triggering conditions apply.
metadata:
  category: "testing-quality"
  author: "Example Maintainer"
  tags: "test-design"
  source: "https://example.com/canonical-source"
  sourceVersion: "upstream release, document, page revision, or commit"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-01-01T12:00:00+00:00"
  updatedBy: "github-copilot/gpt-5.6-sol"
  updatedAt: "2026-01-02T12:00:00+00:00"
---
```

- `name` matches the lower-kebab-case directory name.
- `description` states what the skill does and the distinct situations that should trigger it.
- `metadata.category` matches one catalog group: `agent-tooling`, `android-compose`, `bluetooth`, `build-delivery`, `cryptography`, `documentation`, `formal-methods`, `kotlin-multiplatform`, or `testing-quality`.
- `metadata.author` credits the skill package author, not the upstream project or the model that drafted it.
- `metadata.tags` names a focused topic shared across related skills. Store it as a string for Agent Skills compatibility.
- `metadata.source` identifies the canonical source used to author and refresh the skill.
- `metadata.sourceVersion` records the upstream release, document identifier, dated page revision, or commit used to author or refresh the skill.
- `metadata.createdBy` records the `provider/model` identifier that first created the skill.
- `metadata.createdAt` records the skill's first repository creation time as an ISO 8601 string.
- `metadata.updatedBy` records the `provider/model` identifier that made the latest content or metadata change.
- `metadata.updatedAt` records the latest skill content or metadata update as an ISO 8601 string.
- The body contains version-specific facts, traps, decision points, and exact commands.
- Relative links resolve from the skill directory.

## Contributing

[AGENTS.md](AGENTS.md) is the maintenance guide for people and agents. It covers when to refresh a skill, how to decide whether to keep it, how to change it, and what to check before committing.

In short: a skill belongs here only if it gives an agent something the model can't do reliably by itself. New skills need [eval cases](evals/README.md) that show this.

### Check a skill with SkillEvaluator

[SkillEvaluator 1.5.0](https://github.com/NVIDIA/SkillEvaluator/releases/tag/v1.5.0) supplements the checks above. From the repository root, use `uvx` to check a skill's package, quality, and compatibility with the tool's supported harness profiles. Replace `spotless` with the skill you changed:

```bash
uvx --python 3.13 --from skillevaluator==1.5.0 skillevaluator \
  validate ./spotless --tiers 1 --no-llm --checks schema,quality,harness \
  -r cli,json,html -o "$(mktemp -d)"
```

This local check needs no model key or external scanners. It does not run security scans or verify actual skill activation in Oh My Pi.

The [Skill checks workflow](.github/workflows/skill-checks.yml) runs scanner-backed Tier 1 without a model key. It checks changed skills on pull requests and the full catalog on pushes to `main`, manual runs, and CI setup changes. Open `index.html` from the `skill-evaluator-tier1-attempt-*` artifact. Policy findings and reported partial scans are advisory; scanner failures without usable reports still fail the job. An incomplete scan is not a pass.

The [SkillSpector baseline manifest](.skillevaluator/skillspector-baselines.yaml) maps individual skills to exact findings with a reason for each exception. Pull requests use the target commit’s policy, so changes to a baseline do not apply to the pull request that proposes them. Review a new finding against the source before adding an exception. Source or scanner changes can invalidate fingerprints; baselines do not waive incomplete scans.

### Refresh catalog metrics

From the repository root, run the full-catalog quality check and tokenizer with `uv`, then render the table. Add or remove catalog rows before running this command; use `—` for unmeasured cells in new rows. The renderer rejects reports that omit, duplicate, or add skills relative to the table.

```bash
(
  set -e
  reports=$(mktemp -d)
  trap 'rm -rf -- "$reports"' EXIT
  uvx --python 3.13 --from skillevaluator==1.5.0 skillevaluator \
    tier1 quality-check . -r json -o "$reports"
  uv run --no-project --with 'tiktoken>=0.14' python \
    agent-skills-standard/scripts/count-context.py --root . --json > "$reports/tokens.json"
  python3 .skillevaluator/update-readme.py \
    "$reports/skillevaluator-quality.json" "$reports/tokens.json" > "$reports/README.md"
  mv "$reports/README.md" README.md
)
```

Run the renderer with `--check` to verify the README against the reports without rewriting it. The quality-only command needs no model key and does not replace scanner-backed Tier 1.

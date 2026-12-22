# Agent Skills

Reusable skills for AI coding agents. Each skill packages a focused workflow, domain rules, primary references, and completion checks in a self-contained directory.

The repository uses the Agent Skills layout understood by Oh My Pi and compatible skill loaders. Each skill lives in a directory with a `SKILL.md` file. A skill can also include `assets/`, `references/`, and `scripts/`.

## Available skills

### Agent tooling

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`agent-skills-standard`](agent-skills-standard/) | 3,155 | 100.0 (A) | Audit new and updated Agent Skills packages, gate skill repository commits, migrate catalogs, and add standards-compatible discovery and activation to agent clients. |
| [`omp-skill-hardener`](omp-skill-hardener/) | 3,006 | 100.0 (A) | Mine repeated failures from OMP sessions, turn them into approved skill or `AGENTS.md` changes, and test the new rules. |

### Cryptography

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`aws-lc`](aws-lc/) | 11,051 | 100.0 (A) | Build, integrate, port, test, and troubleshoot AWS-LC libcrypto/libssl, OpenSSL 3 providers, target toolchains, and FIPS build/approval boundaries. |
| [`csidh-ctidh`](csidh-ctidh/) | 7,183 | 100.0 (A) | Design, integrate, implement, review, and test CSIDH-family isogeny group actions, NIKE protocols, and hardware golden models. |
| [`falcon-fn-dsa`](falcon-fn-dsa/) | 8,650 | 100.0 (A) | Implement, integrate, test, and audit Falcon signatures and provisional FN-DSA using the active c-fn-dsa reference. |
| [`libacvp-json-kotlin`](libacvp-json-kotlin/) | 8,003 | 100.0 (A) | Model, parse, validate, and test libacvp and ACVP JSON artifacts in Kotlin. |
| [`nist-cavp`](nist-cavp/) | 3,445 | 100.0 (A) | Find, download, parse, and integrate NIST CAVP archives and ACVP vector sets for cryptographic primitives and components. |
| [`noise-protocol`](noise-protocol/) | 4,549 | 100.0 (A) | Design, integrate, test, and review Noise handshakes, protocol suites, transport states, and key lifecycles. |
| [`ristretto255`](ristretto255/) | 2,982 | 100.0 (A) | Implement, integrate, and review ristretto255, including canonical encoding, hash-to-group, scalars, constant-time operations, protocol use, and RFC vectors. |
| [`wycheproof`](wycheproof/) | 2,762 | 100.0 (A) | Integrate and audit current Project Wycheproof vectors against cryptographic implementations, schemas, and result semantics. |

### Formal methods

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`bend`](bend/) | 8,360 | 97.5 (A) | Install and develop Bend 2 programs, preserve and prove LAWS.bend contracts with BendTT, and validate native/JavaScript execution, parallelism, and foreign effects. |
| [`lean`](lean/) | 9,386 | 97.5 (A) | Install and use Lean 4, manage elan/Lake projects, write programs and proofs, integrate Mathlib, and validate theorem axioms and trust boundaries. |
| [`maude`](maude/) | 10,163 | 100.0 (A) | Install, model, execute, and analyze Maude rewriting-logic specifications with search, LTL checking, strategies, symbolic narrowing, reflection, and SMT prerequisites. |
| [`tamarin-prover`](tamarin-prover/) | 4,749 | 100.0 (A) | Install and use Tamarin Prover to model, prove, inspect, and troubleshoot symbolic security protocol properties. |
| [`verus`](verus/) | 4,704 | 100.0 (A) | Verify Rust with Verus contracts, invariants, and Cargo; use Vermilion for Lean proofs or Charon/Aeneas for functional translation. |

### Android & Compose

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`android-debug-bridge`](android-debug-bridge/) | 5,857 | 100.0 (A) | Install, configure, use, and troubleshoot adb device targeting, USB/Wi-Fi transports, shell commands, apps, files, ports, and diagnostics. |
| [`android-material3-compose`](android-material3-compose/) | 7,774 | 100.0 (A) | Design, implement, review, test, and migrate Android Material 3 interfaces with Jetpack Compose. |
| [`compose-multiplatform`](compose-multiplatform/) | 6,090 | 100.0 (A) | Design, implement, test, and ship shared Compose UI across Android, iOS, desktop, and web. |

### Bluetooth

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`android-ble`](android-ble/) | 7,080 | 100.0 (A) | Implement, migrate, test, and troubleshoot Android BLE scanning, GATT lifecycle, background, permissions, and Android 17 behavior. |
| [`android-ble-gatt-queue`](android-ble-gatt-queue/) | 5,173 | 100.0 (A) | Implement, review, test, and debug coroutine-serialized Android GATT client operations, callbacks, cancellation, and timeout reset. |
| [`android-ble-gatt-server`](android-ble-gatt-server/) | 5,666 | 100.0 (A) | Implement, review, test, and troubleshoot Android local GATT databases, ATT requests, prepared writes, subscriptions, and updates. |
| [`android-ble-gatt-status`](android-ble-gatt-status/) | 5,786 | 100.0 (A) | Diagnose, mitigate, and test Android GATT connection/status failures, including opaque legacy status 133. |
| [`android-ble-inspector`](android-ble-inspector/) | 5,361 | 100.0 (A) | Build, review, test, and troubleshoot Android Compose BLE scanners, GATT trees, operation controls, and value decoders. |
| [`android-bluetooth-sockets`](android-bluetooth-sockets/) | 5,811 | 100.0 (A) | Implement, review, test, and troubleshoot Android RFCOMM and LE CoC socket clients, servers, streams, and lifecycle. |
| [`ble-protocol-stack`](ble-protocol-stack/) | 6,097 | 100.0 (A) | Design, validate, and troubleshoot BLE GAP, GATT, ATT, L2CAP schemas, procedures, caching, and channels. |
| [`ble-throughput`](ble-throughput/) | 5,518 | 100.0 (A) | Measure, model, diagnose, and optimize BLE throughput across PHY, Link Layer, ATT/GATT, mobile, and application queues. |
| [`corebluetooth`](corebluetooth/) | 6,087 | 100.0 (A) | Implement, review, test, and troubleshoot Apple Core Bluetooth central/peripheral apps, lifecycle, data flow, and restoration. |

### Build & delivery

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`act`](act/) | 6,763 | 97.5 (A) | Install, configure, run, and troubleshoot local GitHub Actions with nektos act; select events, jobs, matrices, runner images, and safe credentials while tracking GitHub parity gaps. |
| [`ios-device-support`](ios-device-support/) | 5,818 | 100.0 (A) | Find legacy iPhone DeviceSupport files across filsv and iGhibli using exact iOS/build metadata; distinguish missing images, dropped Xcode support, and modern personalized images. |
| [`kotlin-gradle`](kotlin-gradle/) | 4,514 | 100.0 (A) | Configure, migrate, optimize, and troubleshoot Kotlin Gradle builds, toolchains, compiler options, and caches. |
| [`macos-runner`](macos-runner/) | 3,998 | 100.0 (A) | Set up, harden, and troubleshoot self-hosted macOS GitHub Actions runners; verify launchd, trusted job routing, and Xcode from a smoke workflow. |
| [`maven-central-publishing`](maven-central-publishing/) | 7,271 | 100.0 (A) | Register, configure, validate, publish, and troubleshoot releases through the Sonatype Central Portal. |
| [`remote-xcode-signing`](remote-xcode-signing/) | 11,143 | 100.0 (A) | Build, sign, archive, and export iOS apps on remote Macs over SSH; configure keychain access and evaluate Xcode MCP orchestration. |
| [`xtool`](xtool/) | 3,273 | 100.0 (A) | Install, configure, use, and troubleshoot xtool for SwiftPM-driven iOS development and device deployment. |

### Kotlin & Multiplatform

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`gobley`](gobley/) | 8,928 | 100.0 (A) | Embed Rust in Kotlin Multiplatform with Gobley; generate UniFFI bindings, package native libraries, and diagnose interop builds and lifetimes. |
| [`kotlin-api-reference`](kotlin-api-reference/) | 3,689 | 100.0 (A) | Find and verify versioned, platform-specific Kotlin ecosystem API declarations and source. |
| [`kotlin-coroutines`](kotlin-coroutines/) | 5,709 | 100.0 (A) | Design, implement, test, and troubleshoot Kotlin coroutines, Flow, channels, cancellation, and structured concurrency. |
| [`kotlin-development`](kotlin-development/) | 3,829 | 100.0 (A) | Implement, review, build, test, and troubleshoot Kotlin projects across JVM, Android, Kotlin Multiplatform, JavaScript, Wasm, and Native. |
| [`kotlin-multiplatform`](kotlin-multiplatform/) | 4,720 | 100.0 (A) | Design, configure, migrate, test, publish, and troubleshoot Kotlin Multiplatform targets, source sets, hierarchies, and variants. |
| [`kotlin-native-apple-interop`](kotlin-native-apple-interop/) | 5,284 | 100.0 (A) | Configure, export, import, and troubleshoot Kotlin/Native interoperability with Swift, Objective-C, and Apple frameworks. |
| [`kotlinpoet`](kotlinpoet/) | 6,957 | 100.0 (A) | Generate, review, test, and troubleshoot deterministic Kotlin source with Square KotlinPoet. |
| [`kotlinx-serialization`](kotlinx-serialization/) | 5,515 | 100.0 (A) | Design, configure, evolve, test, and troubleshoot kotlinx.serialization wire formats and schemas. |
| [`ksp`](ksp/) | 7,607 | 97.5 (A) | Configure, author, test, migrate, and troubleshoot Kotlin Symbol Processing consumers and processors. |
| [`skie`](skie/) | 3,543 | 97.5 (A) | Install, migrate, configure, and troubleshoot Touchlab SKIE for Kotlin Multiplatform Swift interop. |
| [`ubique-uniffi`](ubique-uniffi/) | 10,029 | 100.0 (A) | Integrate Rust with Kotlin Multiplatform using OxiKT (formerly Ubique UniFFI); generate bindings, share types across modules, and package target binaries. |

### Testing & code quality

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`arrange-act-assert`](arrange-act-assert/) | 3,364 | 100.0 (A) | Structure, review, and refactor example-based tests into clear Arrange, Act, and Assert phases. |
| [`detekt`](detekt/) | 3,995 | 100.0 (A) | Configure, run, migrate, and troubleshoot detekt static analysis for Kotlin projects. |
| [`gherkin`](gherkin/) | 4,537 | 100.0 (A) | Formulate Gherkin acceptance scenarios, bind Cucumber steps, and verify executable business rules. |
| [`jazzer`](jazzer/) | 8,634 | 100.0 (A) | Integrate and run coverage-guided JVM fuzzing with JUnit or standalone targets, structured mutation, corpus management, and reproducible finding triage. |
| [`kotlin-binary-compatibility`](kotlin-binary-compatibility/) | 4,747 | 100.0 (A) | Configure, run, migrate, and review Kotlin ABI validation with built-in KGP or the legacy validator. |
| [`kotlin-power-assert`](kotlin-power-assert/) | 3,951 | 100.0 (A) | Configure, use, debug, and expose Kotlin Power-assert diagnostics, transformed functions, and assertion APIs. |
| [`kotlinx-benchmark`](kotlinx-benchmark/) | 4,912 | 100.0 (A) | Configure, run, compare, and troubleshoot multiplatform Kotlin microbenchmarks with kotlinx-benchmark. |
| [`kover`](kover/) | 3,324 | 100.0 (A) | Configure, verify, aggregate, and troubleshoot Kotlinx Kover JVM coverage for Kotlin projects. |
| [`lincheck`](lincheck/) | 4,360 | 100.0 (A) | Design, run, interpret, and troubleshoot JVM concurrency tests with Lincheck model checking and stress strategies. |
| [`miri`](miri/) | 7,195 | 97.5 (A) | Install, run, and troubleshoot Miri for Rust undefined-behavior detection, pointer provenance, aliasing, races, cross-target tests, and CI with explicit coverage limits. |
| [`mobile-power-profiling`](mobile-power-profiling/) | 7,250 | 100.0 (A) | Profile iOS/iPadOS and Android app power use, capture device traces, and compare controlled before/after measurements with explicit attribution limits. |
| [`perfetto`](perfetto/) | 8,605 | 100.0 (A) | Record Android/Linux traces, instrument applications, and analyze performance with Perfetto UI, Trace Processor, and PerfettoSQL. |
| [`robolectric`](robolectric/) | 8,458 | 100.0 (A) | Configure and test Android JVM behavior with Robolectric: resources, lifecycle, loopers, SDK matrices, AndroidX, shadows, native graphics, and CI. |
| [`spotless`](spotless/) | 4,678 | 100.0 (A) | Configure, apply, verify, migrate, and troubleshoot Spotless formatting for Gradle and Maven projects. |

### Documentation

| Skill | Context tokens | Tier 1 quality | Purpose |
| --- | ---: | ---: | --- |
| [`diataxis`](diataxis/) | 3,015 | 100.0 (A) | Write, audit, and improve tutorials, how-to guides, reference, explanation, documentation architecture, and documentation quality. |
| [`dokka`](dokka/) | 5,217 | 100.0 (A) | Configure, generate, publish, migrate, and troubleshoot Dokka API documentation for Kotlin and mixed Java projects. |
| [`terminal-diagrams`](terminal-diagrams/) | 4,903 | 100.0 (A) | Design, render, and validate aligned ASCII, Unicode box-drawing, and ANSI-colored terminal or Markdown diagrams. |
| [`zensical`](zensical/) | 6,418 | 100.0 (A) | Install, configure, preview, build, and troubleshoot Zensical documentation sites; migrate MkDocs/Material and prepare static publishing. |

Open a skill's `SKILL.md` for its full procedure and source material.

Context tokens use `tiktoken>=0.14` with the GPT-5.6-compatible `o200k_base` encoding. Each value is the sum of `SKILL.md` and direct files under `assets/` and `references/`; scripts and license files are excluded. Resources load only when needed, so the table is a packaged-context upper bound rather than the cost of every activation.

**Tier 1 quality** is SkillEvaluator 1.5.0’s static score out of 100 and its letter grade, using the packaged rubric. It measures correctness, discoverability, reliability, and efficiency. It is separate from Tier 1’s security and overall verdicts, and does not measure live agent behavior. The rubric deducts points for short skill names; the catalog keeps published names stable. See [Refresh catalog metrics](#refresh-catalog-metrics) to reproduce the scores and token counts.

Each skill has one primary task category, recorded in `metadata.category` and reflected in the catalog above. Categorize by the workflow rather than its implementation language. Categories do not affect skill invocation; names and skill directories remain unchanged at the repository root.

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
npx skills add trancee/skills --skill kotlin-development
```

To make the selected skills available across projects, use global scope:

```bash
npx skills add trancee/skills --global
```

Review each skill before installing it. Skills can direct an agent to edit files, run commands, or access the network.

## Use

Skills with a `description` can be selected automatically when a request matches their scope. You can also invoke one explicitly by name:

```text
Use the nist-cavp skill to add AES-GCM vectors to this test suite.
```

The agent should read `SKILL.md` before acting, follow relative references from the skill directory, and satisfy the skill's completion checks. Explicit project instructions and user requirements still take precedence.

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
npx skills update kotlin-development
```

## Repository layout

```text
skills/
├── README.md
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
- The body contains ordered actions, decision points, constraints, and checkable completion criteria.
- Relative links resolve from the skill directory.

## Contributing

Skill packages are instructions for AI agents, not human tutorials. Use terse imperative steps, explicit branches, exact commands, constraints, and completion gates. Load branch-specific references only when needed; remove repeated explanation without weakening semantics or safety. Human-facing repository documentation, including this README, remains separate. Follow [AGENTS.md](AGENTS.md) when adding or changing a skill.

1. Use `skill-creator` to create a skill or revise its procedure.
2. Run `agent-skills-standard` on every new or updated package before calling the package complete.
3. Give the skill one focused responsibility and a precise discovery description.
4. Put the main procedure in `SKILL.md`. Move fixtures and templates to `assets/`, detailed guidance to `references/`, and executable helpers to `scripts/`.
5. Check canonical origins before refreshes. Compare the pinned baseline with current stable releases or document revisions; distinguish prereleases and historical compatibility branches. Apply relevant upstream changes across the procedure and resources, record exact source evidence, and leave unchanged guidance intact. A newer date alone is not a migration.
6. Keep secrets, credentials, generated output, and machine-specific paths out of the skill.
7. Exercise commands and behavioral procedures in an appropriate disposable environment.
8. After any `SKILL.md`, direct `references/*`, or direct `assets/*` change, run `python3 agent-skills-standard/scripts/count-context.py --root . --baseline HEAD path/to/skill`. Record the `o200k_base` core, resource, total, baseline, and delta counts.
9. Before committing skill repository changes, invoke `agent-skills-standard` again. Re-run its strict audit and token count against the final files, then run metadata, link, discovery, and diff checks.
10. If the catalog changed, run `npx skills add . --list` and confirm that it exposes every intended skill.
11. Use [Conventional Commits](https://www.conventionalcommits.org/) for repository history.

A useful contribution leaves no ambiguity about when the skill applies, what the agent must do, or how completion is verified.

### Check a skill with SkillEvaluator

[SkillEvaluator 1.5.0](https://github.com/NVIDIA/SkillEvaluator/releases/tag/v1.5.0) supplements the checks above. From the repository root, use `uvx` to check a skill's package, quality, and compatibility with the tool's supported harness profiles. Replace `terminal-diagrams` with the skill you changed:

```bash
uvx --python 3.13 --from skillevaluator==1.5.0 skillevaluator \
  validate ./terminal-diagrams --tiers 1 --no-llm --checks schema,quality,harness \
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

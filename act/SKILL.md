---
name: act
description: "Runs GitHub Actions locally with nektos act. Use for events, jobs, matrices, runner images, local secrets, and GitHub parity. Not for Arrange-Act-Assert tests or production runners."
compatibility: "Baseline: act 0.2.99. Container execution requires a reachable Docker Engine API; host execution requires the actual OS/toolchains and is not isolated. Podman is experimental, not a supported-equivalence guarantee. Event helper requires Python 3.9+; downloads and uncached actions/images require network access."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "github-actions"
  source: "https://github.com/nektos/act"
  sourceVersion: "v0.2.99@9ae6f10002ba61c3af7112d2a2df1458e22d872a; current usage guide unversioned; historical act-docs@35cab6107d2afb3269a61dc5de5c15c151a4574f and v0.2.89 behavioral evidence retained"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-09T11:18:41+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# act: local GitHub Actions

## Purpose

1. Identify the repository, workflow file, explicit event, job IDs, dependency jobs, matrix cells, host OS/architecture, and required toolchains. Read every selected job/action before execution, including reusable workflows and local actions.
2. Read `references/security-parity.md`. Treat workflow code as executable code with local file/network access; approve deployment, publication, destructive steps, and credential exposure separately from a local test.
3. Inspect invocation-directory/home/XDG act configuration and `.env`, `.vars`, `.input`, `.secrets` ownership without printing secret values. Existing config can add mounts, privileges, tokens, and flags even to an apparently narrow command.
4. Choose a disposable workspace and minimal non-production credentials. Prefer a container with its daemon socket mount disabled unless the reviewed job needs nested Docker. Host execution is an explicit non-isolated alternative, not a Docker failure fallback.

Gate: exact execution scope, transitive actions, side effects, configuration, and credential boundary are known.

## Prerequisites

1. Read `references/installation-runners.md`. Establish `act --version` and installed `act --help`; the released binary and pinned source take precedence over stale documentation snippets.
2. Container path -> verify Docker daemon/API access, select an image for each exact `runs-on` label with `-P`, and establish architecture/tool availability. macOS/Windows labels do not become those operating systems inside a Linux image.
3. Host path -> use `-P label=-self-hosted` only for reviewed code on a capable host; provision required shells/Node/toolchains. Keep host results distinct from container results.
4. Record image tag/digest and tool versions. Supply explicit platform mappings for unattended runs rather than accepting the first-run size prompt. Preserve existing version/config ownership.

Gate: the selected runner backend executes on the intended OS/architecture; every required label/tool has a deliberate mapping.

## Select and prepare the event

1. Read `references/usage-events.md`. In the target repository, set `workflow` to the reviewed workflow path and `job` to its YAML job ID. Pair `-W` with `-j` to avoid matching that ID in unrelated files:
   ```bash
   act push -W "$workflow" --list -s GITHUB_TOKEN=
   act push -W "$workflow" -j "$job" --graph -s GITHUB_TOKEN=
   ```
2. Always name the event. No-argument runs usually select push but can select the sole available event; `-j` plans a job and its dependencies rather than reproducing GitHub's entire trigger filtering.
3. Event-dependent conditions -> use a sanitized real payload or generate a minimal local payload with the helper below. Add every field the workflow accesses; validate with `python3 -m json.tool local-event.json`.
4. Supply inputs, repository vars, step env, and secrets through their distinct flags/files. Use `-s GITHUB_TOKEN=` for credential-free runs, including planning; omitting it can import the GitHub CLI credential. For approved authenticated runs, use a protected secret file outside the workspace or supply the secret by name via prompt/environment. Keep values out of argv, logs, and version control.
5. Optional matrix narrowing -> repeat `--matrix axis:value` for existing combinations. Inspect logs to confirm a selected cell actually ran; exclusions or absent values can select nothing.

Gate: the plan, event values, config sources, and required contexts match the intended scenario without accidental token injection.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Use `scripts/make-event.py` from this skill's root to seed a local event. Pass the resulting file by absolute path to `act -e` from the workflow repository. The helper emits JSON with `act:true`, not a complete GitHub delivery; see `--help` for supported events.

```bash
python3 scripts/make-event.py workflow_dispatch --input MESSAGE=local > local-event.json
```

## Plan, execute, and inspect

1. Validate schema/plan with `act --validate --strict -W "$workflow" -s GITHUB_TOKEN=`, list, and graph. Then apply the execution limits below.
2. Execute one scoped scenario using an explicit runner mapping, event payload, and non-production credentials. For a container shell-only job:
   ```bash
   act workflow_dispatch -W "$workflow" -j "$job" \
     -e local-event.json -P ubuntu-latest=catthehacker/ubuntu:act-latest \
     --container-daemon-socket=- -s GITHUB_TOKEN=
   ```
   Replace paths/label/image with the reviewed plan. Preserve exit status; verify expected steps, outputs, artifacts, and failures rather than accepting an empty plan or skipped job as success.
3. Artifact actions -> enable `--artifact-server-path` only when needed, choose a reachable address/port, and inspect downloaded files. Cache/image reuse is a separate branch; offline mode is not network isolation.
4. Fresh-copy run first. Use `--bind`, `--reuse`, watch mode, privileged mode, daemon exposure, or alternate network only when the scenario requires their changed state/security semantics.
5. New setup proof -> copy `assets/smoke.yml` into a disposable repository's workflow directory as shown in `references/usage-events.md`. Run the fixture with flavor:beta, MESSAGE, the public LOCAL_PROBE sentinel, and CHANNEL. Verify matrix selection, context values, step/job output propagation, and the result. Keep this fixture out of production CI.

Gate: the intended job/cells and dependency path actually executed; expected values/artifacts and a relevant failure path were observed.

## Limitations

- `-n` requests no container creation, not a sandbox. With act 0.2.89, host steps ran even with `-n`; use list, graph or schema validation for planning. Planning cannot prove runtime behavior.
- Local success cannot verify GitHub permissions/OIDC, environment approvals/secrets, concurrency/cancellation, hosted OS/tool images, or cross-run services. Read `references/security-parity.md`; keep actual GitHub verification for these features.

## Troubleshooting

Locate the first failed boundary: event/job selection, runner/tool, engine/mount, action source/checkout, secret/context, or application command. Fix the owning config or code rather than wiping caches or adding local bypasses. Copy `assets/run-report.md`; record act version, effective config, event/job/matrix, runner, non-secret inputs, observed output and unverified parity. Redact diagnostics before sharing.

- Missing act/daemon/architecture/tool -> follow `references/installation-runners.md`; repair the evidenced prerequisite rather than silently running on the host.
- No stages, skipped cells, unexpected job -> name the event, check `-W`, job ID/needs, event conditions, and matrix exclusions; compare list/graph with actual logs.
- Missing input/var/secret or auth failure -> follow `references/usage-events.md`; distinguish contexts and token availability from GitHub permission enforcement.
- Missing artifact/cache URL -> enable the appropriate local service and prove runner reachability; do not claim cross-run GitHub behavior.
- Event helper error -> correct required event arguments/KEY=VALUE format; stdout is JSON, stderr is actionable diagnostics.
- Local success/GitHub failure -> compare documented parity gaps and actual hosted runner evidence before modifying application behavior.

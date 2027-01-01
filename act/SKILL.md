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
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:35+01:00"
---

# act: local GitHub Actions

## Purpose

Run GitHub Actions workflows locally with act without leaking credentials, running unintended steps or overclaiming GitHub parity.

## Prerequisites

Baseline: act 0.2.99. Container jobs need a reachable Docker Engine API; host jobs need the real OS and tools and are not isolated. Read [setup and config](references/setup-config.md) for engines, images, `.actrc` or stale state. Read [events and parity](references/events-parity.md) for payloads, artifacts, checkout, or a result that differs from GitHub.

## Limitations

Local success does not prove permissions, OIDC, environments, concurrency, cancellation or hosted-image behavior. Verify those on GitHub.

## Traps

- **`-n` is not a safe dry run.** With `-P label=-self-hosted`, act 0.2.99 still executes the shell steps and only labels them `*DRYRUN*`. The flag only disables container creation. Use `--list`, `--graph` or `--validate --strict` to plan.
- **act picks up your GitHub credential.** If `GITHUB_TOKEN` is not set, act gets a token from the GitHub CLI, even for `--list`, `--graph` and `--validate`. Pass `-s GITHUB_TOKEN=` for every run that needs no credential.
- **Nothing selected still exits 0.** A `--matrix` value that matches no combination runs no job and reports no error. Require evidence that the expected steps ran.
- **`-j` skips trigger checks.** It plans the job and its `needs`, even if the named event would not trigger the workflow on GitHub. It takes the job ID, not the display name, and matches that ID in every loaded workflow, so always add `-W`.
- **Inherited config widens a run.** An `.actrc` in your home, XDG or current directory can add mounts, privileges and secrets. Repeated flags add to it; they do not replace it.
- **Workflow code is real code.** It can publish, deploy or delete. Read every selected job and action first. Do not fall back to the host because Docker is missing.

## Run

```bash
act push -W .github/workflows/ci.yml -j test --graph -s GITHUB_TOKEN=
act push -W .github/workflows/ci.yml -j test \
  -P ubuntu-latest=catthehacker/ubuntu:act-latest \
  --container-daemon-socket=- -s GITHUB_TOKEN=
```

Always name the event. `--container-daemon-socket=-` keeps the Docker socket out of job containers; omit it only for reviewed jobs that build images. When a job needs a secret, pass `-s NAME` so that act reads or prompts for the value. Do not put the value on the command line.

## Check the setup

Copy [smoke.yml](assets/smoke.yml) to `.github/workflows/local-smoke.yml` in a disposable repository:

```bash
act workflow_dispatch -W .github/workflows/local-smoke.yml \
  --input 'MESSAGE=Grüezi = local' --var CHANNEL=local \
  -s LOCAL_PROBE=public-smoke-sentinel -s GITHUB_TOKEN= \
  --matrix flavor:beta -P ubuntu-latest=catthehacker/ubuntu:act-latest \
  --container-daemon-socket=- --no-cache-server
```

Expect `prepare` to run only for `beta`, then `verify` to print `Observed dependency output: Grüezi = local/local/beta`. `LOCAL_PROBE` is public test data. `--matrix flavor:alpha` is meant to fail.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Use `scripts/make-event.py` from this skill's root to seed a local event. Pass the resulting file by absolute path to `act -e` from the workflow repository. The helper emits JSON with `act:true`, not a complete GitHub delivery; see `--help` for supported events.

```bash
python3 scripts/make-event.py workflow_dispatch --input MESSAGE=local > local-event.json
```

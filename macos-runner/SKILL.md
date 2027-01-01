---
name: macos-runner
description: "Use for self-hosted macOS GitHub Actions runner registration, launchd, trust, group/label routing, or queue and Xcode failures. Don't use for GitHub-hosted runners, local act, or Apple signing."
compatibility: "Live setup requires a supported macOS host, a dedicated non-admin runner account, GitHub runner administration permissions at the chosen scope, and outbound connectivity to GitHub. Jobs using Docker container actions, job containers, or service containers require Linux runners."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "github-actions"
  source: "https://docs.github.com/en/actions/concepts/runners/self-hosted-runners#self-hosted-runner-security"
  sourceVersion: "actions/runner v2.339.1@2c08e0f25a4a47d58d3b7a04f70bb13cd84861e6; v2.338.2 service implementation and 2026-11-22 Apple Xcode requirements retained"
  createdBy: "github-copilot/gpt-6.2-sol"
  createdAt: "2026-11-22T10:33:29+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:35+01:00"
---

# Self-hosted macOS runner

## Purpose

Register and operate a Mac that runs only trusted GitHub Actions jobs, and prove routing, toolchain and recovery on that Mac.

## Prerequisites

You need a dedicated Mac with a non-admin runner account, permission to manage runners at the chosen scope, and outbound HTTPS to GitHub. iOS jobs also need a full Xcode whose first launch and license steps an administrator has completed.

## Limitations

Docker container actions, job containers and service containers need Linux runners. Use `remote-xcode-signing` for signing and keychains, and `act` for local emulation.

## Trust

- **Do not attach a persistent runner to a public repository** or to anything that runs fork code. Anyone who can change code in an eligible job controls the account and everything left on the Mac, even if the job receives no secrets ([guidance](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners)).
- Labels route jobs; they do not restrict access. For a shared Mac, limit a [runner group](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access) to selected repositories and, where supported, selected workflows. Do not use the default group.
- An ephemeral registration limits the runner to one job. It does not wipe the Mac.
- Keep personal files, SSH keys, signing keys and broad `sudo` rights off the runner account.
- Get approval for the exact host and scope before registering, changing groups, dispatching the smoke job or removing a runner. The operator types tokens at the prompt, in a terminal that is not recorded.

## Set up and prove it

1. Follow [setup](references/setup.md) until the foreground listener prints `Listening for Jobs`, then install the service.
2. Adapt the [smoke workflow](assets/smoke.yml) on the default branch of the permitted private repository. Remove the Xcode checks for a Mac without Xcode. Use a unique label to prove one Mac rather than a pool.
3. Dispatch it. In the job log, check the runner name, architecture and Xcode version, then check that the runner returns to Idle. A skipped job or a working SSH session proves nothing.

For a repository-scoped runner, groups do not apply. Replace the template's `runs-on` mapping with labels:

```yaml
runs-on: [self-hosted, macOS, ARM64, trusted-macos-arm64]
```

On Intel, use `X64` in the labels and checks, and expect `uname -m` to print `x86_64`.

For a queued job, an offline runner, tools missing only in jobs, updates or removal, read [operations](references/operations.md).

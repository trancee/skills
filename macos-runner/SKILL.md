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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T18:48:56+01:00"
---

# Self-hosted macOS runner

## Purpose

Register and operate an Apple silicon or Intel Mac that runs only trusted GitHub Actions jobs. Prove the intended routing, toolchain, and unattended recovery on the actual Mac.

## Prerequisites

Require a supported macOS host, a dedicated non-admin runner account, approved GitHub runner administration at the chosen scope, and outbound HTTPS to GitHub. For iOS jobs, the Mac administrator must install a compatible full Xcode and complete first-launch/license requirements.

## Limitations

Labels select capabilities, not access. An ephemeral runner registration limits job count; it does not wipe the Mac. The bundled user LaunchAgent does not establish pre-login availability. Docker container actions, job containers, and service containers need Linux runners. Route Apple signing/keychain provisioning to `remote-xcode-signing` and local Actions emulation to `act`.

## 1. Decide who can run code on the Mac

1. Identify the target repository/organization, protected refs, allowed workflows, runner account, expected credentials, and whether it must recover before anyone logs in. Read [GitHub's self-hosted runner security guidance](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners).
2. Use a dedicated host and non-admin account with no personal files, SSH keys, signing keys, or broad `sudo` grants. Keep public repositories, forks, and other untrusted code off persistent runners. A private repository is not enough: anyone who can cause arbitrary code to run in an eligible job must be trusted with the host and its retained state. A job not receiving GitHub secrets can still reach what the runner account can access.
3. For one trusted private repository, consider repository scope. For a shared fleet, restrict an organization/enterprise [runner group](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access) to selected trusted repositories and, where supported, selected workflows at protected refs. Do not fall back to a broadly available default group. For jobs outside the trust boundary, use GitHub-hosted runners or disposable isolated hosts.
4. Obtain direct approval for the exact host/scope before runner registration, group/permission changes, publishing or dispatching the smoke workflow, or permanent removal. Have the operator enter registration/removal tokens at the runner prompt in an unrecorded terminal. Keep TLS validation, Gatekeeper and macOS privacy controls in force; route trust, package validation and permission failures to the responsible administrator for a narrowly scoped repair.

## 2. Install and register

Follow [setup](references/setup.md). Use the version and checksum for the chosen scope and architecture. Prove the listener reaches `Listening for Jobs` in the foreground under the runner account before installing the service. For unattended recovery, prove the required login/reboot behavior on the Mac.

## 3. Route a trusted smoke job

1. Check the runner's reported group, labels and Idle status under **Settings → Actions → Runners** at its registration scope. Check that the repository can see the runner or group.
2. Adapt the [smoke template](assets/smoke.yml) as a manual workflow on the default branch of the permitted private repository. Select the runner group for shared scope or the labels-only form in [Examples](#examples) for repository scope. Omit Xcode probes for non-Xcode hosts; use a unique label when proving one Mac rather than a pool.
3. Dispatch only from the reviewed default branch after access restrictions are in place. Verify the job ran on the intended runner (job setup log), passed the architecture and intended Xcode/SDK checks, and returned the runner to Idle. A skipped job, a green `actionlint`, or a successful SSH probe is not runner verification.

## Examples

For an approved repository-scoped Apple silicon runner with the custom `trusted-macos-arm64` label, replace the template's group mapping with:

```yaml
runs-on: [self-hosted, macOS, ARM64, trusted-macos-arm64]
```

For Intel, use `X64` in both labels and checks, use the actual custom label, and expect `uname -m` to report `x86_64`.

## Available Resources

| Resource | Read when |
| --- | --- |
| [Setup](references/setup.md) | Installing or changing the account, native architecture, registration scope, or service mode. |
| [Smoke workflow](assets/smoke.yml) | Preparing a manual job to prove trusted routing, native architecture, and optionally Xcode/SDK. |
| [Operations](references/operations.md) | Diagnosing queued/offline runners, environment differences, updates, maintenance, or retirement. |

## Troubleshooting

- Idle runner with queued job -> compare exact group/labels, repository visibility, and workflow/ref access; do not broaden permissions to test routing.
- Offline -> inspect `./svc.sh status`, the plist named by `.service`, and private runner logs under the runner account. Stop the service before foreground diagnosis.
- Interactive shell works but service job fails -> compare account, tool paths, and Xcode/SDK in the job; use explicit job-scoped paths before changing the service environment.

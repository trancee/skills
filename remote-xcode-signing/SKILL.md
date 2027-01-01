---
name: remote-xcode-signing
description: "Use for remote iOS signing over SSH: Xcode archives/exports, CI keychains, certificate trust, profiles, or Xcode MCP. Don't use for notarization, App Store upload, or Linux cross-builds."
compatibility: "Needs a remote macOS account, full Xcode, authorized signing assets and SSH. Xcode 27.2 and 27.3 need macOS 26.6+. Apple's MCP bridge needs an open project and consent in Xcode. The settings inspector needs Python 3.11+."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "ios-delivery"
  source: "https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates"
  sourceVersion: "Xcode 27.3 and 27.2 release notes and external-agent guide, read 2027-01-01; TN3161, TN3125; Apple threads 690923 and 253761477; MobileBuildMCP 2.7.1@d13ff0c707b0681769cf31da0eb42c4f94ceafff"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-07T12:13:08+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:19+01:00"
---

# Remote Xcode Signing

## Purpose

Archive, export and verify a signed iOS app on a remote Mac over SSH, without a GUI, and find out why signing fails there. Optionally connect an Xcode MCP server.

## Prerequisites

- A dedicated non-admin macOS account reached over SSH, whose host key the Mac's operator has confirmed.
- Full Xcode with first launch and license done by an administrator.
- Signing assets you are allowed to use. The inspector needs Python 3.11+.

Get explicit approval before importing private keys, changing trust or keychain search lists, enabling MCP access, registering devices or contacting Apple's provisioning service.

## Limitations

Settings checks and simulator builds do not prove that a private key works or that a device accepts the app. An MCP server does not manage credentials. Notarization, App Store upload and Linux builds are out of scope. The signing script and SSH configurations in the references have not been run on a real remote Mac.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package with the path to private captured settings. The helper reads JSON locally and emits allowlisted fields; review identifiers before sharing the report.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-signing-settings.py` | Inspect every executable bundle target without connecting to the Mac or modifying credentials. | `python3 scripts/inspect-signing-settings.py /path/to/remote-settings.json --json` |

Options: `--target` (repeatable) for a subset, `--team-id` to check the team, `--strict` to fail on warnings.

## Workflow

1. **Connect.** Use one account for keychain, build and any Xcode session:

   ```bash
   ssh -T -o BatchMode=yes -o StrictHostKeyChecking=yes -o ForwardAgent=no build-mac \
     'id -un; sw_vers; /usr/bin/xcodebuild -version'
   ```

   If the host key does not match, stop and ask the operator. Do not accept the new key yourself.
2. **Check settings.** Capture `xcodebuild -showBuildSettings -json` and run the inspector on it. Every app and extension needs its own team, bundle ID and profile. Commands: [archive-export.md](references/archive-export.md).
3. **Prepare the keychain.** Read [keychains-trust.md](references/keychains-trust.md) before changing anything. Use a job keychain with only the intended identity, add it to the search list without replacing the list, leave the default keychain alone, and hold the account lock until cleanup.
4. **Prove the key works.** Sign a throwaway binary in the same SSH session. An identity that is merely listed can still fail.
5. **Archive, then export** as separate steps, with a copy of [ExportOptions.plist](assets/ExportOptions.plist) for manual signing. Export signs again, so the keychain must stay unlocked.
6. **Verify the exported app**: signature, team, entitlements and profile of the app and each extension. Only a device test proves installation.
7. **Clean up.** Remove only what the job added, and confirm that the search list and default keychain match the snapshot. If they do not, keep the evidence for the operator rather than overwriting newer settings.

For agent access to Xcode, read [mcp-over-ssh.md](references/mcp-over-ssh.md). MCP is never required for signing.

## Related skills

`macos-runner` covers self-hosted GitHub runners, `xtool` builds from Linux, and `ios-device-support` devices Xcode cannot prepare.

## Example

`security find-identity` lists the expected identity, but signing the throwaway binary returns `User interaction is not allowed`. The identity is present; access to its key is not. Check the unlock and the partition list, and get approval before changing them.

## Troubleshooting

| Message | Look at |
|---|---|
| `CSSMERR_TP_NOT_TRUSTED`, chain warning | Missing intermediate certificate. Partition lists do not fix it |
| `errSecInternalComponent` | The lines before it: chain, locked keychain or key access |
| `User interaction is not allowed`, `-25308` | Locked keychain or missing key access; no dialog can appear over SSH |
| No valid identity | Private key missing (a `.cer` has none), expired, chain, or wrong search list |
| Profile does not match | That target's own profile, not a global override |
| MCP works, signing fails | The keychain in the same account |
| MCP parse error | Output on stdout from the shell profile, or a PTY |

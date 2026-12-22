---
name: remote-xcode-signing
description: "Use for remote iOS signing over SSH: Xcode archives/exports, CI keychains, certificate trust, profiles, or Xcode MCP. Don't use for notarization, App Store upload, or Linux cross-builds."
compatibility: "Build/sign execution requires a remote macOS account, full compatible Xcode, authorized signing assets, and SSH access. Apple MCP currently documents Settings consent and an open Xcode project; historical Xcode 27 headless preview is not a stable guarantee. MobileBuildMCP 2.7.1 is separate. Settings inspector requires Python 3.11+."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "ios-delivery"
  source: "https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates"
  sourceVersion: "Apple signing threads 690923/253761477; Xcode 27.3 stable release notes and external-agent guide; historical Xcode 27 headless preview; MobileBuildMCP 2.7.1@d13ff0c707b0681769cf31da0eb42c4f94ceafff"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-07T12:13:08+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Remote Xcode signing

## Purpose

Build, archive, locally export, and verify a signed iOS app in the actual remote Xcode/SSH context, with optional MCP orchestration.

## Prerequisites

Require a dedicated non-admin macOS account, SSH access with an independently verified host key, compatible full Xcode with administrator-completed first launch/license, and authorized signing assets. The captured-settings inspector needs Python 3.11+.

## Limitations

MCP is not a signing prerequisite or credential manager. Apple's documented bridge requires consent in Xcode and an open project; historical headless preview behavior is not a stable contract. Static inspection cannot prove key use, macOS signing, or device installability. Notarization, App Store upload, and Linux cross-builds are out of scope.

## 1. Contract and transport

1. RECORD remote SSH alias/account, repository revision/path, full Xcode path/version, project or workspace, shared scheme, configuration, app/extensions, Team ID, bundle IDs, distribution method, and manual/automatic signing policy.
2. USE the same dedicated non-admin account for keychain provisioning, SSH build, and any Xcode/MCP session. Verify the host key independently with the Mac operator before pinning it; require strict host-key checking, batch authentication and `ForwardAgent=no`. On a mismatch, stop and have the operator verify the intended Mac and any key rotation.
3. SELECT direct `xcodebuild` for reproducible archive/export.
4. READ `references/source-evidence.md` when reconciling the supplied guides, trust errors, or claims about headless MCP.
5. REQUIRE explicit authorization before importing private keys, changing certificate trust/search lists, enabling MCP permissions, registering devices, or contacting Apple's provisioning service. Keep publishing/upload outside this workflow.

Gate: one authorized host/account, build tuple, signing/distribution contract, and mutation scope.

## 2. Preflight in the actual SSH session

READ `references/archive-export.md`. Pin `DEVELOPER_DIR` per process instead of changing a shared Mac's global Xcode selection.

1. CHECK `id -un`, `sw_vers`, `xcodebuild -version`, SDKs, installed `xcodebuild -help`, and first-launch/license completion. Initial Xcode installation/license acceptance is an administrator prerequisite, not a silent build-step repair.
2. DISCOVER schemes and effective target settings; capture `xcodebuild -showBuildSettings -json` using the intended project/workspace, scheme, configuration, and device destination.
3. Use the [inspector](#available-scripts) on the captured JSON. Keep raw settings private; build settings can contain environment or project secrets.
4. REVIEW per-target device platform, team, bundle ID, signing enabled/style, and manual profile selection. Inspector findings are configuration evidence, not certificate trust/private-key-use proof.

Gate: selected Xcode and scheme resolve; effective device signing settings match every app/extension.

## 3. Establish usable signing assets

READ `references/keychains-trust.md` before keychain/profile changes.

1. PREFER a dedicated CI user plus a job-owned file-based keychain containing only the intended signing identity. A `.cer` without its matching private key cannot sign; provision an authorized `.p12` or existing usable identity.
2. SEPARATE three failures: certificate chain/trust, locked keychain, private-key ACL/partition access. Unlocking alone cannot repair all three.
3. VERIFY the leaf's issuer, validity, EKU, and matching Apple intermediate. Preserve System Default trust. The supplied threads' WWDR G3 System-keychain workaround is historical evidence, not permission to install arbitrary roots or always-trust everything.
4. CONFIGURE `/usr/bin/codesign` access and the documented `apple:` partition on the intended job key only. Prefer owner-provisioned identities or a reviewed credential integration; the reference's CLI password arguments require separate approval of process-argument exposure on an isolated Mac.
5. HOLD exclusive access to the account's signing state from setup through archive, export and cleanup. Use the reference's host-local lock for search-list changes and remove only the job entry on teardown; leave the default unchanged. Stage profiles per target.
6. RUN `security find-identity -v -p codesigning` and a real disposable Mach-O signing probe in the same SSH context. A visible identity is insufficient until private-key signing succeeds without a dialog.

Gate: correct identity/chain and profiles; noninteractive key use succeeds in SSH; state-restoration ownership explicit.

## 4. Archive, export, and verify

READ `references/archive-export.md`; manual export -> COPY `assets/ExportOptions.plist` and replace team/profile mappings from effective targets plus the installed help.

1. ARCHIVE for `generic/platform=iOS` with unique DerivedData, archive, result bundle, and log paths. Retain per-target signing settings; no `CODE_SIGNING_ALLOWED=NO` as a signing-error workaround.
2. AUTOMATIC provisioning only when authorized: supply `-allowProvisioningUpdates` and a configured account or permitted App Store Connect authentication key. A `.p8` authenticates portal operations; it is not the app's code-signing private key.
3. EXPORT the archive separately with `-exportArchive`, `-archivePath`, `-exportPath`, and `-exportOptionsPlist`. Select local export, not upload.
4. PRESERVE exit status across log capture; require the expected archive and IPA rather than trusting a formatter's success text.
5. VERIFY the exported app's signature, identity/team, every embedded executable bundle, embedded profile/entitlements, and expected distribution method. Device installability additionally requires the appropriate device/profile policy and an actual device test.
6. COPY only intended artifacts/logs back over SSH; exclude keychains, `.p12`/`.p8`, secret files, and private search-list snapshots.

Gate: archive/export succeed; exported signatures and provisioning match the contract; installation claims have device evidence.

## 5. Add MCP only when it earns its access

READ `references/mcp-over-ssh.md` before choosing/configuring any server.

1. DISTINGUISH Apple `xcrun mcpbridge`, historical Xcode 27 early headless-preview evidence, MobileBuildMCP (formerly XcodeBuildMCP), and separately named third-party servers. The preview is not the current documented stable bridge contract.
2. LAUNCH stdio servers on the Mac through `ssh -T`; no PTY or stdout banners. Configure remote absolute executable paths, working directory, and environment; local client env is not automatically transmitted by SSH.
3. APPLE documented bridge -> have the remote user approve the Intelligence setting and open the intended project in Xcode. For a historical headless-preview experiment, verify the exact installed release, help/status, transport and approved narrow scope. If that release cannot enforce the approved scope, use direct `xcodebuild`.
4. MOBILEBUILDMCP -> pin release, opt out of telemetry if required, advertise only needed workflows, and keep signing assets configured independently.
5. VERIFY MCP initialize/tools-list, select the intended project/scheme, then exercise one allowed build. Archive/export/signing capabilities must be present in that exact server's tools; otherwise use the direct CLI workflow, not an invented MCP operation.

Gate: authenticated SSH stdio works; server capabilities/permissions explicit; signing proof still comes from the Mac's actual build/keychain.

## 6. Restore and report

1. WAIT for dependent processes to finish. Remove only job-owned profiles, keychain and secrets; verify the original keychain list/default before releasing the account lock. If the state differs, retain the private evidence for the Mac operator rather than replacing newer settings with the snapshot.
2. COPY `assets/remote-build-report.md`; fill source revision, host/toolchain, settings, signing probe, archive/export, signature/profile verification, MCP branch, cleanup, and limits without credential values.
3. NO accessible Mac, signing assets, or device -> finish configuration/source checks and identify exactly which execution evidence remains unavailable. Linux checks cannot establish macOS signing success.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package with the path to private captured settings. The helper reads JSON locally and emits allowlisted fields; review identifiers before sharing the report. Add repeatable `--target` only for intentional subsets, `--team-id` to assert the known team, and `--strict` to fail on warnings.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-signing-settings.py` | Inspect every executable bundle target without connecting to the Mac or modifying credentials. | `python3 scripts/inspect-signing-settings.py /path/to/remote-settings.json --json` |

## Examples

If `security find-identity` lists the expected identity but the disposable Mach-O probe returns `User interaction is not allowed`, identity discovery passed but noninteractive private-key use did not. Follow the private-key-use branch in [signing trust](references/keychains-trust.md); obtain approval for any access change before retrying.

## Troubleshooting

- Chain warning / `CSSMERR_TP_NOT_TRUSTED` -> issuer/intermediate availability and System Default trust in SSH; partition ACL changes do not repair a missing chain.
- `errSecInternalComponent` -> inspect preceding diagnostics; distinguish chain, unlock, and private-key permission failures before changing state.
- `User interaction is not allowed` / `-25308` -> unlocked intended keychain plus narrow key-use permissions; no GUI prompt can be assumed in headless SSH.
- No valid identity -> matching private key, certificate validity/EKU/chain, search list, account, and installed Apple intermediates.
- Profile mismatch -> per-target team/bundle ID/certificate/entitlements/expiry/device/distribution; not one global profile override.
- MCP works but signing fails -> repair keychain/provisioning in the same remote account; MCP is not a trust bypass.
- MCP reports no Xcode/project -> have the remote user confirm consent in the documented Xcode settings and open the intended project. Use direct `xcodebuild` when the required session or approved narrow access is unavailable.
- MCP stdio parse failure -> remove PTY/startup stdout noise; keep diagnostics on stderr; test host authentication separately.

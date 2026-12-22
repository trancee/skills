---
name: xtool
description: "Use for xtool SwiftPM iOS builds/deployment on Linux, WSL, or macOS: Darwin SDK, Apple auth, USB pairing, Developer Mode, and signing. Don't use for Xcode-only or non-iOS work."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "ios-delivery"
  source: "https://xtool.sh/"
  sourceVersion: "xtool 1.25.1@8c65edfb55d29bdadb8b854a0915400955f61c0c; 1.25.0 release notes and GHSA-fjh4-3q2j-6vh6; pinned Swift 6.4/Xcode 27.1 Linux guide"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:26:56+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# xtool

## Purpose

Set up xtool, prove a linked SwiftPM iOS app, then verify signing, installation, and launch on the intended device when authorized.

## Prerequisites

Match the host guide to the selected xtool release. The documented Linux tuple for 1.25.1 is official Swift 6.4 from Swift.org/Swiftly plus Xcode 27.1 for the Darwin SDK; a matching version string alone does not prove a distribution Swift build has cross-target modules. macOS needs full Xcode with the iPhoneOS SDK. The environment checker needs Python 3.9+.

## Limitations

Native Windows requires WSL; for device work use USBIPD passthrough and Linux `usbmuxd`. The host checker cannot verify USBIPD state. A linked `.app` is not proof of signing, install, or launch; without device access report those as unverified. Route Xcode-only and non-iOS work elsewhere.

## 1. Scope+branch

1. READ current [overview](https://xtool.sh/documentation/xtool/) + host install guide.
2. RECORD host/arch/goal/device/account mode/current Swift-Xcode-xtool exact versions; inspect `xtool --help` + `xtool help SUBCOMMAND`.
3. Linux/WSL -> READ [Linux/WSL setup](references/linux-wsl.md). macOS -> READ [macOS setup](references/macos.md).

## 2. Preflight

Use the [environment checker](#available-scripts) after selecting the host tuple. Resolve missing executable/host/version first. Add `--xcode-xip PATH` to check a Linux/WSL archive path and `--require-device-tools` for device/toolchain preflight. Linux Swift under `/usr` is a warning; require a linked-app build to prove the toolchain.

## 3. Install+setup

1. Install current AppImage (Linux/WSL) or Homebrew/app (macOS); CLI on `PATH`; executable bit preserved.
2. Upgrade: retain prior binary until the new binary builds the existing project. On shared Linux hosts, follow the credential storage remediation in `references/linux-wsl.md` before using persisted credentials; do not revert to an affected release.
3. VERIFY `xtool --version` + `xtool --help`.
4. Have the operator run interactive `xtool setup` and enter API key/password/2FA only at the xtool prompt; never chat/argv/log/history.
5. API Key requires paid program; Password uses private APIs and any Apple ID.
6. Linux/WSL: supply compatible `Xcode.xip`; generate/install Darwin SDK.
7. VERIFY `xtool auth status` reports logged in. Use the environment checker's `--require-auth` only as the credential owner. On Linux/WSL also require `xtool sdk status` installed and `swift sdk list` containing `darwin` (`--require-sdk`); macOS uses the Xcode iPhoneOS SDK.

## 4. Build proof

1. `xtool new NAME` disposable OR target project.
2. READ `references/project-config.md` before generated-file/`xtool.yml` edits.
3. RUN `xtool dev build` in package.
4. PASS only linked `.app`; SDK listing/install alone insufficient.
5. SDK-module failure => compare exact xtool+official Swift+Xcode point release with docs/releases/issues; never patch partial SDK first.

## 5. Configure

- preserve roles: `Package.swift`, `xtool.yml`, `.sourcekit-lsp/config.json`
- unique bundle ID; intended SwiftPM product
- ordinary resources via SwiftPM/`Bundle.module`; root `xtool.yml.resources` only bundle-root files
- only current documented plist/icon/entitlement/extension fields
- editor Swift/SourceKit-LSP; Windows uses WSL remote
- config change -> `xtool dev build` before signing/device

## 6. Device

1. Connect+unlock USB device.
2. WSL: USBIPD bind+attach. Linux: `usbmuxd`; `ideviceinfo` if available.
3. RUN `xtool dev`.
4. First pair: device owner accepts Trust and enters passcode on-device; rerun after pairing interruption.
5. If required, device owner approves and completes Developer Mode setup on-device.
6. Untrusted developer => device owner verifies and approves the intended identity in **Settings > General > VPN & Device Management**.
7. PASS only install+launch. No device => build proof only; signing/install/launch unverified.

## 7. Report

Copy `assets/setup-report.md`; record host/arch/paths/versions, redacted auth state, SDK, artifact, device boundaries, and remove disposable artifacts.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package, not the target Swift project. Use version floors from the selected host guide. `--require-auth` invokes `xtool auth status`, which can update existing credential file permissions on Linux; run it only as the credential owner. `--require-sdk` is the Linux/WSL Darwin SDK check.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/check-environment.py` | Inspect xtool and Swift versions for the documented Linux tuple; no auth probe. | `python3 scripts/check-environment.py --min-swift 6.4` |

## Examples

From the generated `Hello` Swift package, after host setup:

```bash
xtool dev build
```

Expect the linked `xtool/Hello.app` at the default output path. Use this build-only proof before provisioning or installing on a phone.

## Troubleshooting

- Missing CLI -> check `PATH`, binary location, and AppImage mode.
- Linux Swift absent or resolving under `/usr` -> select an official Swift toolchain and rebuild.
- Auth fails -> check `xtool help auth`; on older pins compare the 1.24.0 HTTP 503 fix and 1.25.0 SMS 2FA/non-2FA login fixes before retrying. Repair auth separately from SDK extraction; pause for private operator input when credentials are needed.
- Cache/temp storage -> from 1.25.0, set `XTL_TMPDIR` explicitly; `TMPDIR` no longer controls it. Do not script against the default path.
- SDK or framework/module errors -> check `xtool help sdk`, disk space, XIP and exact Swift/Xcode point releases against current docs; do not hand-patch SDK aliases, `SwiftShims`, `Darwin` or module maps.
- Config fails -> compare product/plist/entitlement/resource names with the reference and installed help.
- Device fails -> isolate transport, pairing, Developer Mode, signing, install, and launch. For trust or Developer Mode, state the exact device setting for the owner and resume `xtool dev` only afterward.

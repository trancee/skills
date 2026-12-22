---
name: xtool
description: "Installs/configures/builds/deploys/debugs xtool SwiftPM iOS apps on Linux, WSL, macOS. Use for Darwin SDK, Apple auth, device pairing, Developer Mode, signing/install/launch. Don't use for Xcode-only, Android, or unrelated Swift."
metadata:
  category: "build-delivery"
  source: "https://xtool.sh/"
  sourceVersion: "xtool 1.25.1@8c65edfb55d29bdadb8b854a0915400955f61c0c; 1.25.0 release notes and GHSA-fjh4-3q2j-6vh6; pinned Swift 6.4/Xcode 27.1 Linux guide"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:26:56+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T15:53:07+01:00"
---

# xtool

## 1. Scope+branch

1. READ current [overview](https://xtool.sh/documentation/xtool/) + host install guide.
2. RECORD host/arch/goal/device/account mode/current Swift-Xcode-xtool exact versions; inspect `xtool --help` + `xtool help SUBCOMMAND`.
3. Linux|WSL -> READ `references/linux-wsl.md`. macOS -> READ `references/macos.md`. Native Windows => WSL+USB passthrough.
4. Linux: prefer official Swift.org/Swiftly; matching version string insufficient.

## 2. Preflight

Resolve `scripts/` from the activated package, not the target Swift project. Documented Linux tuple for 1.25.1: official Swift 6.4 + Xcode 27.1; match the host guide to the selected xtool release before installing.

```bash
python3 scripts/check-environment.py --min-swift 6.4
```

Add as needed: `--xcode-xip PATH`; `--require-device-tools`.
Resolve missing executable/host/version first. Linux Swift under `/usr` => warning; later `xtool dev build` required.

## 3. Install+setup

1. Install current AppImage (Linux/WSL) or Homebrew/app (macOS); CLI on `PATH`; executable bit preserved.
2. Upgrade: retain prior binary until the new binary builds the existing project. On shared Linux hosts, follow the credential storage remediation in `references/linux-wsl.md` before using persisted credentials; do not revert to an affected release.
3. VERIFY `xtool --version` + `xtool --help`.
4. RUN interactive `xtool setup`.
5. Human enters API key/password/2FA only in xtool prompt; never chat/argv/log/history.
6. API Key requires paid program; Password uses private APIs and any Apple ID.
7. Linux/WSL: supply compatible `Xcode.xip`; generate/install Darwin SDK.
8. VERIFY:
   ```bash
   python3 scripts/check-environment.py --min-swift 6.4 --require-auth --require-sdk
   ```
   Require `xtool auth status` logged in; `xtool sdk status` installed; `swift sdk list` contains `darwin`.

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

## 7. Diagnose+report

- missing CLI -> `PATH`, location, AppImage mode
- auth -> `xtool help auth`; on older pins compare the 1.24.0 HTTP 503 fix and 1.25.0 SMS 2FA/non-2FA login fixes before retrying; repair auth without SDK re-extract
- cache/temp storage -> from 1.25.0, use `XTL_TMPDIR` for an explicit location; `TMPDIR` no longer controls it. Do not script against the default path.
- SDK -> `xtool help sdk`, XIP, disk, exact pairing
- framework links/SDK aliases/`SwiftShims`/`Darwin`/module map -> supported Xcode point release, not hand patch
- device -> isolate USB transport, pairing, Developer Mode, signing, install, launch
- config -> compare product/plist/entitlement/resource names with reference+help
- OUT: copy `assets/setup-report.md`; record host/arch/paths/versions, redacted auth state, SDK, artifact, device boundaries; remove disposable artifacts

## Fail

- docs != memory => docs + actual build proof
- credential needed => pause for private human input
- official Swift absent/`/usr` warning => select official toolchain; rebuild
- no device => report `.app` only
- trust/Developer Mode => exact human setting; resume `xtool dev`

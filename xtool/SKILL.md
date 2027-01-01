---
name: xtool
description: "Use for xtool SwiftPM iOS builds/deployment on Linux, WSL, or macOS: Darwin SDK, Apple auth, USB pairing, Developer Mode, and signing. Don't use for Xcode-only or non-iOS work."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "ios-delivery"
  source: "https://xtool.sh/"
  sourceVersion: "xtool 1.27.0@b01c20ff2158286152c3c410786afc43e91dae02; release notes 1.24.0-1.27.0 and 2.0.0 betas; GHSA-fjh4-3q2j-6vh6"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:26:56+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:03:17+01:00"
---

# xtool

## Purpose

Set up xtool, prove that a SwiftPM iOS app links, then sign, install and launch it on an authorized device.

## Prerequisites

- Linux or WSL: official Swift 6.4 from swift.org or Swiftly, and the Xcode 27.1 XIP for the Darwin SDK. This is the pair in the xtool 1.27.0 guide.
- macOS: full Xcode with the iOS SDK. xtool replaces Xcode's build system, not its SDK.
- The checker needs Python 3.9+.

## Limitations

Native Windows needs WSL. A linked `.app` does not prove signing, installation or launch; without a device, report those as unverified. The checker cannot see USBIPD state.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package, not the target Swift project.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/check-environment.py` | Inspect xtool and Swift versions for the documented Linux tuple; no auth probe. | `python3 scripts/check-environment.py --min-swift 6.4` |

Optional checks: `--xcode-xip PATH`, `--require-device-tools`, `--require-sdk` (Linux/WSL Darwin SDK), and `--require-auth`. The last one runs `xtool auth status`, which can change credential file permissions on Linux; run it only as the credential owner.

## Install and set up

Linux/WSL:

```bash
curl -fL "https://github.com/xtool-org/xtool/releases/latest/download/xtool-$(uname -m).AppImage" -o xtool
chmod +x xtool
mkdir -p ~/.local/bin && mv xtool ~/.local/bin/
```

macOS: `brew install xtool-org/tap/xtool`.

Then the operator runs `xtool setup` and types credentials only at its prompt, never in chat, arguments or logs. Two login modes:

- **API key:** a Team Key with the App Manager role. Needs a paid membership.
- **Password:** works with any Apple ID, but uses private Apple APIs.

Setup on Linux/WSL also asks for the XIP. Check the result:

```bash
xtool auth status
xtool sdk status   # Linux/WSL
swift sdk list     # Linux/WSL: must contain "darwin"
```

On Linux, WSL, or an older installation, read [references/linux-wsl.md](references/linux-wsl.md) first. It covers the credential-permission advisory and USB.

## Build, then deploy

1. In the package, or a throwaway one from `xtool new Hello`, run `xtool dev build`. Success is a linked `xtool/<Name>.app`; an installed SDK alone proves nothing.
2. Before editing `xtool.yml`, entitlements, resources or extensions, read [references/project-config.md](references/project-config.md). Build again after each change.
3. Connect and unlock the device, then run `xtool dev`. The owner accepts Trust, enables Developer Mode, and approves the developer under **Settings > General > VPN & Device Management**. Run it again after an interrupted pairing.

## Version notes

| Version | Change |
|---|---|
| 1.27.0 | Fixes login errors `-29004` and `-20970` and an app-group race. **Apple ID users must log in again after updating** |
| 1.26.0 | Uses `ani.sidestore.io` for anisette data by default; override with `XTL_OMNISETTE_URL`. Retries login 503s |
| 1.25.0 | `XTL_TMPDIR` replaces `TMPDIR`. macOS cache moves to `~/Library/Caches/sh.xtool`. Free teams are limited to one app group |
| 2.0.0 betas | `xtool xcode install PATH` replaces `xtool sdk`; adds Metal, asset catalogs and SwiftData macros. No stability promise |

Use `xtool help SUBCOMMAND` for the installed version.

## Related skills

`remote-xcode-signing` covers Xcode archives on a Mac, and `kotlin-native-apple-interop` Kotlin frameworks. Xcode-only or non-iOS work does not belong here.

## Example

From the generated `Hello` package, `xtool dev build` leaves `xtool/Hello.app`. Report "build proven; signing, install and launch unverified" until `xtool dev` runs on a device.

## Troubleshooting

- Missing Apple modules on Linux: `which swift` under `/usr` is often a distribution build without cross-target modules. Use the swift.org toolchain.
- SDK, `SwiftShims`, `Darwin` or module-map errors: compare the exact xtool, Swift and Xcode point releases with the guide. Do not patch the extracted SDK.
- `AFCClient.Error.muxError` in WSL: see [references/linux-wsl.md](references/linux-wsl.md).

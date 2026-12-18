# xtool Linux/WSL

REFRESH [host guide](https://xtool.sh/documentation/xtool/installation-linux).

## Prereqs

Current guide: official Swift 6.4 from [Swift.org](https://swift.org/install/linux)/Swiftly; distro builds may omit Apple cross-target modules.
```bash
which swift
swift --version
usbmuxd --help
```
Debian/Ubuntu: `sudo apt-get install usbmuxd`.
Windows: WSL+USBIPD; bind+attach device to active distro; xtool runs inside WSL.
The [1.25.1 guide](https://github.com/xtool-org/xtool/blob/1.25.1/Documentation/xtool.docc/Installation-Linux.md) calls for Xcode 27.1; preserve the exact point release/path. Historical xtool 1.17.0 proof: Swiftly 6.3.2 + Xcode 26.4.1 passed, Xcode 26.6 failed SDK finalization/module maps. That evidence does not validate 1.25.1; rerun a linked-app build with the selected tuple.

## AppImage

```bash
curl -fL "https://github.com/xtool-org/xtool/releases/latest/download/xtool-$(uname -m).AppImage" -o xtool
chmod +x xtool
mkdir -p ~/.local/bin
mv xtool ~/.local/bin/
xtool --help
```
System-wide `/usr/local/bin` only if intended.

## Existing installations on shared Linux

For [GHSA-fjh4-3q2j-6vh6](https://github.com/xtool-org/xtool/security/advisories/GHSA-fjh4-3q2j-6vh6), update the stable line to 1.25.1 or later and run `xtool auth status` as the credential owner so existing file permissions are updated. The advisory lists 2.0.0-beta.4 as the fixed beta, not a required migration. If another user may have accessed credentials, plan affected Apple API key, account session and signing identity rotation with the owner. Confirm the exact revocations first; updating permissions cannot undo a prior disclosure. macOS Keychain storage is not affected by this issue.

## Setup

```bash
xtool setup
```
Credentials only terminal prompt. API Key=paid program; Password=any Apple ID+private APIs. Supply compatible XIP.
```bash
xtool auth status
xtool sdk status
swift sdk list
```
Require auth, installed SDK path, `darwin`; then disposable `xtool dev build` proof.

1.21.0 obtains clang resources from the Swift toolchain, prunes Xcode during XIP installation, and dynamically links the AppImage executable. [Release notes](https://github.com/xtool-org/xtool/releases/tag/1.21.0): diagnose toolchain/library/resource paths before altering extracted SDK files.

## Device

USB connect+unlock; `ideviceinfo` if available; accept Trust+passcode; pairing interruption => rerun `xtool dev`.

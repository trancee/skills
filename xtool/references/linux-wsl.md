# xtool on Linux and WSL

Based on the [Linux guide](https://xtool.sh/documentation/xtool/installation-linux) for 1.27.0. Newer Xcode releases are not automatically supported: with xtool 1.17.0, Xcode 26.4.1 worked and 26.6 failed while finalizing the SDK module maps. Keep the working xtool binary and XIP until a new pair has built your project.

## Credential files on shared machines

Older versions stored credentials readable by other local users ([GHSA-fjh4-3q2j-6vh6](https://github.com/xtool-org/xtool/security/advisories/GHSA-fjh4-3q2j-6vh6)). Fixed in 1.25.1 and 2.0.0-beta.4. macOS Keychain storage is not affected.

1. Update. Do not go back to an affected version.
2. Run `xtool auth status` as the credential owner. This corrects the permissions of existing files.
3. If someone else may have read them, agree with the owner on rotating the API key, Apple account session and signing identity. Fixing permissions does not undo exposure.

## USB

- Linux: install `usbmuxd` (`sudo apt-get install usbmuxd` on Debian/Ubuntu). `ideviceinfo` confirms the connection.
- WSL: bind and attach the phone with USBIPD, then run everything inside WSL.
- `AFCClient.Error.muxError` in WSL: [xtool-org/xtool#19](https://github.com/xtool-org/xtool/issues/19) describes relaying through iTunes on Windows instead.

Editing from Windows: use the editor's WSL remote mode, and keep the generated `.sourcekit-lsp/config.json`.

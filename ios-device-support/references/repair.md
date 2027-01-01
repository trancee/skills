# Check and install a legacy image

Prefer the image from a compatible Xcode that Apple distributes. Use a third-party archive only when that is not available, and call the result unverified until the phone works.

## Do not run the repositories' installers

- [filsv/iOSDeviceSupport](https://github.com/filsv/iOSDeviceSupport/tree/bae78cebf7d2453b77825d464ef2a015164aafd5) reaches iOS 16.6. Its installer hardcodes `Xcode.app`, changes ownership and permissions, and installs 16.5 under the names 16.7, 16.8 and 16.9. Its README link for 12.2 (16E5181e) points to a 12.1 file.
- [iGhibli/iOS-DeviceSupport](https://github.com/iGhibli/iOS-DeviceSupport/tree/3dd2d899550ddc253db40e6eabe145600d4bd773) reaches 16.4. Its `deploy.py` extracts many archives by default, and its version option matches substrings, not an exact build.

A renamed folder still holds the old image. If someone proposes 16.6 for a 16.7 phone, describe it as exactly that substitution.

## Check the archive

1. Download only the chosen file, from the commit-pinned URL that the helper prints, into an empty staging directory.
2. Compare its size and Git blob hash. The blob hash is the SHA-1 of `b"blob " + str(size).encode() + b"\0" + content`, not the plain SHA-1 of the file.
3. List the entries before extracting. Reject absolute or `..` paths, symlinks and unexpected files. Ignore `__MACOSX` and `._` entries.
4. Require a nonempty `DeveloperDiskImage.dmg` and `DeveloperDiskImage.dmg.signature` in the same folder of the same archive. Never mix pairs.

The signature file being present does not mean it was validated. iOS 17+ bundles look different: they contain a DMG, a `BuildManifest` and `Firmware`.

## Install

Get approval to change that specific Xcode. Then:

1. Quit Xcode and disconnect the phone.
2. Copy the one version folder to `Platforms/iPhoneOS.platform/DeviceSupport/` under the selected developer directory. The user-level `~/Library/Developer/Xcode/iOS DeviceSupport` is a different cache.
3. If that folder name already exists, stop and compare. Move it to a recorded backup outside `DeviceSupport` only if replacement was approved.
4. Do not change ownership or permissions recursively, and do not clear other caches.
5. Open Xcode, reconnect the phone, and run the install, launch or debug action that failed.

Only that last step proves the repair. A successful build, a listed device or a simulator run does not. If it fails, remove only the folder you added, restore the backup, and go back to the support range and the exact error.

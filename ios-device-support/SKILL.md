---
name: ios-device-support
description: "Use when Xcode cannot prepare an iPhone: look up legacy DeviceSupport by iOS build or diagnose dropped support and personalized DDIs. Don't use for simulators, signing, or firmware restores."
compatibility: "Lookup: Python 3.9+, HTTPS to public GitHub APIs; optional libimobiledevice idevice_id/ideviceinfo and usbmuxd for an already paired USB device. Xcode repair/verification requires macOS and the physical device. Legacy image/signature lookup is for iOS below 17; modern personalized images and Xcode support-range limits require a separate compatibility decision."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "ios-delivery"
  source: "https://github.com/filsv/iOSDeviceSupport"
  sourceVersion: "filsv/iOSDeviceSupport@bae78cebf7d2453b77825d464ef2a015164aafd5; iGhibli/iOS-DeviceSupport@3dd2d899550ddc253db40e6eabe145600d4bd773; Apple Xcode 27.3 stable release notes and 26.6/27.x Device Support table"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-10-27T21:07:39+00:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:35+01:00"
---

# iPhone DeviceSupport

## Purpose

Find out why Xcode cannot prepare a connected iPhone. When a legacy support image really is missing, find candidates for the exact iOS version and build.

## Prerequisites

You need the phone's `ProductVersion` and `BuildVersion`, not its model name. The helper needs Python 3.9+ and, for a USB query, `libimobiledevice` with `usbmuxd`. A repair needs the Mac, its full Xcode and the phone.

## Limitations

The two archives the helper searches are third-party. A matching filename or hash does not prove that Apple made the image or that debugging will work. No repair was ever exercised on a physical device while writing this skill.

## Decide first

1. **iOS 17 or later:** these phones use personalized images that Xcode and CoreDevice prepare. No archive contains a fix. Use a supported Xcode. Do not rename a 16.x image, and do not apply the old `DVTEnableCoreDevice` workaround.
2. **iOS below the selected Xcode's device range:** use an older Xcode on a macOS version it supports. A copied image cannot restore support that Xcode dropped.
3. **Trust, pairing, lock, Developer Mode or signing error:** fix that. The owner must confirm prompts on the phone.
4. **Supported iOS 16 or earlier with a missing image:** look it up below, then follow [repair](references/repair.md).

Use Apple's **Device Support** column, not the SDK, deployment target or simulator range ([table](https://developer.apple.com/xcode/system-requirements/)):

| Xcode | Supported macOS | iOS on devices |
| --- | --- | --- |
| 15.4 | Sonoma 14.x | 12 or later |
| 16.4 | Sequoia 15.3 to Tahoe 26.1.x | 15 or later |
| 26.3 | Sequoia 15.6 to Tahoe 26.x | 15 or later |
| 26.6 | Tahoe 26.2 to 26.x | 15 or later |
| 27.3 | Tahoe 26.6 or later | 17 or later |

So an iOS 15 or 16 phone on Tahoe 26.6 needs Xcode 26.6, not images copied into 27.x. An iOS 13 phone needs Xcode 15.4 on Sonoma. If the project needs a newer SDK than that Xcode has, report the conflict.

Set `DEVELOPER_DIR` for command-line work instead of changing `xcode-select`. It does not affect an Xcode app that is already open. CoreDevice may not list old phones at all; `ideviceinfo -s -u UDID -x` can still read them once paired.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Keep saved device metadata and UDIDs private. Pin `--filsv-ref` and `--ighibli-ref` to repeat a lookup; keep both sources for a complete legacy search.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/find-support.py` | Look up one already paired USB device; add `--udid` if several are connected. Legacy lookups read the public inventories; the helper does not download images, pair, or install. | `python3 scripts/find-support.py` |
| `scripts/find-support.py` | Read a saved device property list without a live USB query. | `python3 scripts/find-support.py --device-plist /path/to/private/device-info.xml` |
| `scripts/find-support.py` | Look up a known version and build. | `python3 scripts/find-support.py --ios-version 10.1 --build-version 14B72` |

| Exit | Meaning |
| --- | --- |
| 0 | Ranked candidates. An exact build label ranks above a version-only match, whose build is unverified. |
| 3 | No automatic choice: iOS 17+, a prerelease build, a patch-level mismatch, a file labelled by Xcode source, or no match. Not a success. |
| 2 | The lookup failed, for example through a GitHub rate limit. This is not "no match". |

Example: `--ios-version 17.0 --build-version 21A329` prints `"status": "modern-personalized-route"`, lists no candidates and exits 3, without network access.

In a label such as `16.4(FromXcode_14.3(14E222b))`, `14E222b` is an **Xcode** build, not the phone's iOS build.

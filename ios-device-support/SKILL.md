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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Find the right iPhone DeviceSupport candidate

## Purpose

Identify why Xcode cannot prepare a connected iPhone and, when a legacy image is missing, rank actual DeviceSupport candidates for its exact iOS version and build.

## Prerequisites

Collect ProductVersion/BuildVersion from an already trusted USB device, a private saved property list, or explicit input. Lookup requires Python 3.9+; USB discovery additionally needs `libimobiledevice` and `usbmuxd`, and legacy inventory lookup needs HTTPS access to the public GitHub API. Repair and verification require macOS, the selected full Xcode installation, and the intended physical device.

## Limitations

[filsv/iOSDeviceSupport](https://github.com/filsv/iOSDeviceSupport) and [iGhibli/iOS-DeviceSupport](https://github.com/iGhibli/iOS-DeviceSupport) are third-party legacy inventories, not compatibility authorities. iOS 17+ uses personalized images through supported Xcode/CoreDevice. A copied image cannot restore dropped Xcode protocol or OS support, and a filename match does not establish payload authenticity or device operation.

## Step 1: Identify the device and the actual failure

1. Record the connected device's exact **ProductVersion and BuildVersion**, selected Xcode version/build and developer directory, macOS version, and first relevant prepare/install/debug error. A model name or iOS major alone cannot select a support image.
2. Read `references/compatibility-installation.md` before proposing a repair. Compare Apple's **Device Support** range for that Xcode, not its SDK, deployment target or simulator range. If the device OS was genuinely dropped, prefer a supported older Xcode plus compatible macOS/host; copying a DDI cannot restore a removed protocol stack or official support.
3. Distinguish trust/pairing/locked-device or USB failure from a missing legacy image, modern image personalization, or signing/build error. Hand Trust, pairing and Developer Mode prompts to the device owner; resume after the owner confirms setup or use the offline identity route for lookup only.
4. Verify the intended Mac/account before a remote query or change. Identify the selected installation with the session's `DEVELOPER_DIR` or `xcode-select -p` and verify `xcodebuild -version` under that selection. Use the verified developer directory for this task and leave host-wide Xcode selection unchanged.

Gate: exact device OS/build and actual Xcode support-range/failure classification are known. Any missing Mac/device evidence remains explicit.

## Step 2: Look up the actual inventory

1. Read `references/selection-and-verification.md` for connected-device discovery, offline identity, matching precedence, multiple sources and payload checks.
2. Use [the lookup helper](#available-scripts). For multiple USB devices select `--udid` explicitly; the helper will not choose an arbitrary phone or pair it. Without local device access, select saved metadata from the correct host or supply the exact version/build.
3. For iOS **17+**, follow the `modern-personalized-route` result and supported Xcode/CoreDevice preparation. These two repositories are not a source of modern personalized DDI support. Do not fabricate a `17.0.zip`, rename a 16.x image, or apply the historical private DVT defaults workaround as a general fix.
4. For older iOS, require complete inventories of both repositories, immutable resolved commits, existing paths and ranked candidates. An exact build-labelled file outranks an unlabelled exact-version file. An Xcode build embedded in `FromXcode...` is not an iOS BuildVersion.
5. Keep equal-ranked candidates visible across sources. Generic versions have unverified build compatibility; annotated sources, patch fallbacks and prerelease-looking generic matches require review. Exit 3 means no automatic selection, not success. Never substitute arbitrary nearest versions or treat renaming as compatibility proof.

Gate: candidate identity and real pinned URLs are established, or a specific modern/review/no-match route is reported without an invented file.

## Step 3: Verify source and package before changing Xcode

1. Prefer the corresponding image from an authorized compatible Apple Xcode distribution when available. For third-party candidates, review the pinned source/provenance and download only the intended file(s) to owned staging; do not execute either repository's bulk installer or pipe a remote script into a shell.
2. Compare reported sizes and Git blob identities, compute local SHA-256, list archive members and safely stage only the intended regular files. Require the paired nonempty `DeveloperDiskImage.dmg` and `.dmg.signature` from the same package; inspect actual contents rather than assuming the zip label guarantees the payload's build.
3. Preserve version/build mismatches and competing source payloads in the record. A matching hash proves content identity relative to that repository, not Apple authenticity. A signature filename's presence is not signature validation.
4. Reapply the compatibility gate: missing legacy files may justify a narrowly reviewed repair; a dropped OS range requires a supported toolchain/host path or an explicitly acknowledged unsupported experiment, never a guaranteed repair claim.

Gate: staging/provenance/pair structure are checked and the exact proposed destination, permissions, backup and rollback scope are reviewed.

## Step 4: Apply only an authorized repair and verify the phone

1. Follow the compatibility reference's manual installation branch only after authorization to modify that specific Xcode installation. Preserve existing files; no bulk extraction, recursive ownership/permission changes, global Xcode selection change, or unrelated cache removal.
2. Close Xcode, add only the reviewed missing version directory under the selected developer directory's `Platforms/iPhoneOS.platform/DeviceSupport`, then reconnect/reopen and let Xcode prepare the device. Existing contents or conflicting version directories require deliberate resolution, not silent overwrite.
3. Require the intended development action to work on that physical phone: successful prepare plus the requested install/launch/debug operation. Archive inspection, device enumeration, a simulator run, or a successful build alone cannot establish device support.
4. On failure, capture the exact error and remove only this operation's owned addition or restore its reviewed backup. Reassess protocol/toolchain/trust/personalization issues rather than repeatedly renaming images.

Gate: actual device behavior is observed; otherwise label installation/debug compatibility unverified and identify the unavailable prerequisite.

## Step 5: Report the evidence and limits

Copy `assets/device-support-report.md`. Fill device version/build without private identifiers, selected Xcode/macOS, Apple support range, source revisions, ranked choice, payload checks, authorized changes, physical-device outcome and rollback. Distinguish **file found**, **package verified**, **Xcode support established**, and **device operation exercised**.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Keep saved device metadata and UDIDs private. Pin `--filsv-ref` and `--ighibli-ref` to repeat a lookup; keep both sources for a complete legacy search.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/find-support.py` | Look up one already paired USB device. Legacy lookups read the public inventories; the helper does not download images, pair, or install. | `python3 scripts/find-support.py` |
| `scripts/find-support.py` | Read a saved device property list without a live USB query. | `python3 scripts/find-support.py --device-plist /path/to/private/device-info.xml` |

## Examples

A phone reporting iOS 17.0, build `21A329`, can be classified locally without USB or GitHub access:

```bash
python3 scripts/find-support.py --ios-version 17.0 --build-version 21A329
```

Expect JSON with `status: modern-personalized-route`, no candidate ZIPs, and exit 3. Continue with Xcode/CoreDevice, not legacy archive lookup.

## Troubleshooting

- No/multiple USB devices or query failure -> check cable, unlock, usbmuxd, permissions and existing trust on the correct host; choose an explicit UDID or use offline metadata. The helper does not pair devices.
- Missing build/non-numeric version -> read the device's actual information; never use an Xcode build or guess a minor version.
- GitHub error/rate limit/truncated tree/redirect outside `https://api.github.com` -> report lookup unavailable, not no match.
- No exact build/version -> report review/no-match, available relevant candidates and unresolved compatibility; no README fallback or renaming guarantee.
- Existing support pair but prepare still fails -> inspect the selected Xcode's support range and current device diagnostic; additional ZIP copies are not a substitute for diagnosis.
- Modern personalized image or genuinely dropped OS -> supported Xcode/CoreDevice or compatible older Xcode/macOS/host, not a legacy DDI copy.

---
name: android-ble
description: "Use for Android BLE scans, advertising, GATT connections, Nearby Devices, CompanionDeviceService/connectedDevice, MTU or Android 17 re-pairing. Don't use for GATT queues, servers or sockets."
compatibility: "Targets Android 17/API 37 while preserving explicit branches for Android 12/API 31 Nearby Devices permissions, Android 13/API 33 memory-safe GATT APIs, and Android 14/API 34 foreground-service types/MTU behavior. Android 17 affects all apps and target-37 apps differently; verify live behavior pages and SDK stubs. Helper requires Python 3.11+ and defusedxml 0.7.1."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://developer.android.com/develop/connectivity/bluetooth/ble/ble-overview"
  sourceVersion: "Android BLE guides and Android 17 behavior pages read 2027-01-01; API 37.2 Bluetooth reference"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T23:09:17+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:58:17+01:00"
---

# Android BLE

## Purpose

Build, migrate or diagnose Android BLE scanning, advertising, GATT-client connections, background sessions and pairing. This skill also owns Android Bluetooth permissions, foreground-service rules and every Android 17 Bluetooth change.

## Prerequisites

- Know the app's min/compile/target SDK, its merged manifest, and the Android/OEM/peer devices it must support. Compile against SDK 37.2 to use minor-release APIs.
- Radio, background and bond behavior need physical devices. The inspector needs `uv`, or Python 3.11+ with `defusedxml==0.7.1`.

## Limitations

The inspector only flags source candidates; it does not resolve every build variant. An emulator pass proves nothing about radio, OEM background or bond behavior, so report untested branches as unverified.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the consumer app. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find SDK levels (including version catalogs), manifest entries, and BLE lifecycle candidates to review. | `uv run --script scripts/inspect-project.py --root path/to/android-project --json` |

## Choose the background mechanism

| Need | Use |
| --- | --- |
| Wake a dead process when a device appears | Filtered `startScan(filters, settings, PendingIntent)`, then short Worker/job work |
| Presence or a long-lived link to an associated accessory | `CompanionDeviceManager` and `CompanionDeviceService` |
| A long transfer or connection the user can see | `connectedDevice` foreground service, started while visible or under a documented exemption |

Process death always closes GATT. Persist logical identity and progress, then reconnect, rediscover and rewrite CCCDs. Use one mechanism; workers, alarms and services that each reconnect will fight. Details: [background-companion.md](references/background-companion.md).

## Version differences

| Applies to | Change |
| --- | --- |
| Target 31+ | Runtime `BLUETOOTH_SCAN`, `BLUETOOTH_CONNECT`, `BLUETOOTH_ADVERTISE`; see [permissions-manifest.md](references/permissions-manifest.md) |
| API 33+ | Value-taking writes and value-bearing read/notify callbacks replace mutable `.value` |
| Target 34+ | `connectedDevice` service type, its permission and a runtime prerequisite are enforced |
| Android 14+ | The first client's MTU request becomes 517; later requests are ignored |
| API 37 | `connectGatt(Context, ...)` overloads are deprecated in favor of `BluetoothGattConnectionSettings` plus an `Executor` |
| API 37.2 | RSSI/pathloss connection thresholds and `onConnectionUpdated`; plain `SDK_INT >= 37` is not a sufficient guard |

[gatt-lifecycle.md](references/gatt-lifecycle.md) has the connection code and the 37.2 guard. Read [android17.md](references/android17.md) for re-pairing, background audio, activity launch or loopback work; some of those changes hit every app, not just target 37.

## Traps

- Unfiltered callback scans stop when the screen turns off. Filter by service UUID, manufacturer data or service data. See [scanning-advertising.md](references/scanning-advertising.md).
- Check `status` before `newState`. Ignore callbacks from an older `BluetoothGatt` instance.
- `setCharacteristicNotification` is local only. Notifications start after the CCCD write succeeds.
- `onServiceChanged` invalidates every discovered object. Fail queued work and rediscover.
- Opportunistic mode is not auto-connect; they are separate settings.
- BLE data from a paired device is accessible to all apps on the phone. Protect sensitive data at the application layer.
- An address, name or RSSI is not identity. Use the association, the bond or an authenticated application ID.
- Link role (central/peripheral) and GATT role (client/server) are independent. Name both in logs.

## Related skills

- `android-ble-gatt-queue`: serializing client operations, cancellation, timeouts, CCCD and reliable writes.
- `android-ble-gatt-status`: failed connections, status 133, retries.
- `android-ble-gatt-server`: local `BluetoothGattServer`.
- `android-bluetooth-sockets`: RFCOMM and L2CAP CoC, including target-37 EOF.
- `ble-protocol-stack` for GATT schemas, `ble-throughput` for speed, `android-debug-bridge` for adb.

## Example

An associated accessory needs presence and long-lived connectivity: use Companion Device Manager with `CompanionDeviceService`. After process death, restore the logical accessory ID, connect with a fresh GATT, rediscover, and report ready only after the CCCD writes succeed.

## Verify

Test on Android 17 and representative Android 12–16 OEM devices: permission denied and revoked, Bluetooth off, screen off, process kill, bond loss and repair, and user stop. Compile with 37.2 and check that minor-release calls are skipped on 37.0/37.1. Keep timestamped status logs, `adb shell dumpsys bluetooth_manager` and an HCI snoop, without addresses, keys or payloads.

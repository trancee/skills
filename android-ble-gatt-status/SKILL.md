---
name: android-ble-gatt-status
description: "Diagnoses Android GATT failures. Use for status 133, failed connections/discovery, stale callbacks, retry leaks, or OEM/HCI evidence. Don't use for routine BLE features or BluetoothSocket errors."
compatibility: "Android BluetoothGatt client through API 37.2. GATT_CONNECTION_TIMEOUT needs API 35. The analyzer needs Python 3.11+ and defusedxml 0.7.1."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://developer.android.com/reference/android/bluetooth/BluetoothGatt"
  sourceVersion: "Android API 37.2 BluetoothGatt and BluetoothGattCallback reference, read 2027-01-01"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T09:54:21+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:00:02+01:00"
---

# Android BLE GATT Status Diagnosis

## Purpose

Find the cause of Android client GATT failures, from connection submission to discovery and operations, and separate app lifecycle bugs from platform, radio, security and peer failures before choosing a retry policy.

## Prerequisites

- Have the failure details, an authorized physical Android device and peer, and at least one known-good device to compare. Record OS build and firmware.
- The analyzer needs `uv`, or Python 3.11+ with `defusedxml==0.7.1`. Get approval before changing device settings, enabling HCI capture, resetting, reinstalling or exporting traces.

## Limitations

The analyzer is static. App statuses narrow down where a failure happened; proving a controller, radio or peer cause needs lower-layer evidence.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the consumer app. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find status handling, attempt checks, retry scheduling, and close paths without altering the project or device. | `uv run --script scripts/inspect-project.py --root path/to/android-project --json` |

## Status values

| Status | Meaning |
|---|---|
| 133 (`0x85`) | No public constant exists, and it proves no cause. Record it raw. It is not `GATT_FAILURE` |
| 143 | `GATT_CONNECTION_CONGESTED` |
| 147 | `GATT_CONNECTION_TIMEOUT`, API 35+: peer likely out of range or not connectable |
| 257 | `GATT_FAILURE` |
| 5, 8, 15 | authentication, authorization, encryption required |

Always record the status with the stage it came from: connect, discovery, MTU, CCCD or operation. The same number means different things at different stages. A callback status is not an HCI reason unless a trace ties them together. On API 37.2, the status of `onConnectionUpdated` describes only the parameter change, not connection setup or loss.

## Fix app bugs first

1. Check `status` before `newState`. Only `GATT_SUCCESS` with `STATE_CONNECTED` is a connection.
2. Act on the callback's `gatt` argument. A shared field may already hold the next attempt; clear it only if it is the same object.
3. On failure: retire the attempt, fail its queued work, `close()` that GATT, then schedule a retry. Scheduling first leaks the client and can overlap attempts.
4. To leave a live connection: `disconnect()`, wait for the callback up to a deadline, then `close()`. "Never close before `STATE_DISCONNECTED`" leaks when that callback never comes. For failed or cancelled connects, close at once.
5. Retry with a new `connectGatt`. Do not call `connect()` on a failed instance or reuse its characteristics.
6. Start discovery right after success. A fixed delay such as 500 ms needs a measured, device-specific reason.

Do not:

- call hidden `BluetoothGatt.refresh()` by reflection; rely on Service Changed
- toggle Bluetooth from code; apps targeting 33+ cannot, and a user toggle is a diagnostic step, not a fix
- blame "stack corruption" on the strength of a 133

## Find the boundary

Change one thing at a time and count successes and failures:

- same phone with a known-good peer, then same peer with another phone
- a generic BLE client on the failing phone
- direct or auto-connect, first connect or reconnect, bonded or not, fresh or stale scan result, near or far

Then collect logs using [evidence.md](references/evidence.md). If controls do not separate the causes, report "unknown"; that is a valid result.

## Retry

Retry only failures that can pass by themselves: timeouts, congestion and opaque statuses with a recent scan result. Do not retry missing permission, Bluetooth off, user cancel, pairing rejection, bad configuration or a schema fault. Use one cancellable scheduler with capped exponential backoff, jitter and a total budget. Details: [retry-policy.md](references/retry-policy.md).

## Related skills

`android-ble` owns connection settings, permissions and bond repair. `android-ble-gatt-queue` owns operation timeouts. `android-ble-gatt-server` owns server failures, `android-bluetooth-sockets` owns socket errors, and `android-debug-bridge` covers adb.

## Example

Attempt 7 reports `status=133, newState=STATE_DISCONNECTED` before discovery, and there is no controller trace. Record "connect callback, 133 (0x85), disconnected, cause unknown". Close attempt 7, then test a known-good peer and another phone. Do not start discovery.

## Verify

With fakes and virtual time, test non-success with `STATE_CONNECTED`, a late callback from an old GATT, a callback racing the timeout, and cancellation during backoff. Each attempt must close once, and only one retry may be pending. Then repeat the device comparison with the same attempt counts before and after the fix.

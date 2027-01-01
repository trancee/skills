---
name: android-ble-gatt-server
description: "Builds local Android BluetoothGattServer apps. Use for service publication, ATT requests, prepared writes, per-central CCCD/MTU and notification flow. Don't use for client queues or advertising."
compatibility: "Targets Android BluetoothGattServer from API 18 through API 37.2. Prefer API 33+ value-taking notifyCharacteristicChanged. The public server onConnectionUpdated callback requires the 37.2 SDK and is absent on 37.0/37.1. Inspector requires Python 3.11+ and defusedxml 0.7.1."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://developer.android.com/reference/android/bluetooth/BluetoothGattServer"
  sourceVersion: "Android API 37.2 BluetoothGattServer reference and AOSP main source read 2027-01-01; Bluetooth Core 6.3 Vol 3 Part G §3.3.3.3"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T09:30:06+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:17+01:00"
---

# Android BLE GATT Server

## Purpose

Publish a local Android GATT database, answer ATT requests, commit prepared writes atomically, and manage subscriptions and notification flow for each central.

## Prerequisites

- Have the GATT schema and access policy; design them with `ble-protocol-stack`. Know the supported SDK levels.
- Testing needs a physical Android server device and at least one real client. The inspector needs `uv`, or Python 3.11+ with `defusedxml==0.7.1`.

## Limitations

Source inspection and callback fakes do not prove peer or OEM behavior. A successful notification callback does not prove that the peer app processed the value.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the consumer app. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find service publication, request/response, subscription, notification, and teardown candidates. | `uv run --script scripts/inspect-project.py --root path/to/android-project --json` |

## Publish

1. Open one server with the application context. `openGattServer` can return null, and it takes no executor, so move callback work onto one serial owner yourself.
2. Add included services before their parent. Call `addService`, then wait for `onServiceAdded` with `GATT_SUCCESS` before adding the next one. `true` only means the request started.
3. Start advertising (`android-ble`) after every required service is published.
4. Changing a live database sends clients a Service Changed update. Test rediscovery on real clients, which may hold a stale cache.

## Keep state per central

`BluetoothGattCharacteristic` and `BluetoothGattDescriptor` objects are shared by all centrals. Keep these outside them, keyed by device and server instance:

- CCCD values, negotiated MTU, authorization
- staged prepared writes
- the notification queue

`getService(uuid)` and `getCharacteristic(uuid)` return the first match. If UUIDs repeat, match the object instance.

Never call `getConnectedDevices`, `getConnectionState` or `getDevicesMatchingConnectionStates` on `BluetoothGattServer`: each always throws `UnsupportedOperationException`. Track connections from `onConnectionStateChange`, checking `status` before `newState`. `BluetoothManager` with `BluetoothProfile.GATT` gives only a system-wide snapshot.

## Answer requests

- Every read gets exactly one `sendResponse`, including failures. A missing response blocks the client; a second one is an error. If `sendResponse` returns false, treat the session as failed.
- Writes get a response only when `responseNeeded` is true.
- Check the instance, property, security, authorization, offset, length and encoding before changing anything.
- Do slow work elsewhere. ATT transactions time out at 30 seconds, after which the client cannot use that bearer.
- `preparedWrite == true` must not change the stored value.

Offsets, status codes and the prepared-write transaction are in [requests-writes.md](references/requests-writes.md).

## Notify

- Notify only centrals whose CCCD enables that mode. `confirm = true` sends an indication.
- On API 33+ pass the bytes explicitly and check for `BluetoothStatusCodes.SUCCESS`. The older overload reads the shared mutable value. Values over 512 bytes throw `IllegalArgumentException`.
- Wait for `onNotificationSent` before sending another. It reports only device and status, so keep one send in flight for the whole server unless you have proven per-device correlation.
- Record the in-flight item before calling, and clear it if the call is rejected.

CCCD bits, bonded persistence and timeout handling are in [subscriptions-notifications.md](references/subscriptions-notifications.md).

## Close

Stop advertising, refuse new requests, fail queues and staged writes, cancel connections, then `close()` once. Ignore late callbacks. Reopening creates new service objects; do not reuse old ones.

## Version notes

- `BluetoothGattServerCallback.onConnectionUpdated` needs compile SDK 37.2; the override does not compile against 37.0 or 37.1.
- `BluetoothGattConnectionSettings` configures client connections, not servers.
- Target 31+ needs `BLUETOOTH_CONNECT`; `android-ble` owns permissions, background limits and process death.

Remote client operations belong to `android-ble-gatt-queue`; sockets belong to `android-bluetooth-sockets`.

## Example

Central A writes `01 00` to a CCCD. Unbonded central B never subscribes. A reads back `01 00`, B reads `00 00`, and only A receives updates. After unbonded A reconnects, it reads `00 00` until it subscribes again.

## Verify

Test two centrals with different CCCDs and MTUs; zero, end and out-of-range read offsets; prepared-write gap, overlap, cancel and disconnect; fast and failed notification callbacks; and bonded versus unbonded reconnects. Use an Android and a non-Android client, and capture an HCI trace without addresses or payloads.

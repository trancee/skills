---
name: corebluetooth
description: "Builds Apple Core Bluetooth central/peripheral apps. Use for scan/connect, GATT and ATT, advertising, L2CAP, delegate flow control, background or restoration. Don't use for Android or PHY tuning."
compatibility: "Apple Core Bluetooth on current SDKs; check symbol availability at the deployment target. No advertising on watchOS, tvOS or visionOS. The inspector needs Python 3.11+."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://developer.apple.com/documentation/corebluetooth"
  sourceVersion: "Apple Core Bluetooth documentation including the iOS 27 Channel Sounding sample, read 2027-01-01; archived background guide 2013-09-18"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T08:33:01+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:03:17+01:00"
---

# Core Bluetooth

## Purpose

Build and debug Apple Core Bluetooth apps in the central and peripheral roles: managers and delegates, GATT work, advertising, flow control, L2CAP, background execution and state restoration.

## Prerequisites

- Know the platforms and deployment targets, and check each symbol's availability there.
- Radio, background and restoration behavior needs physical devices; the Simulator does not prove it. The inspector needs Python 3.11+, not Xcode.

## Limitations

- `CBPeripheralManager` cannot advertise on watchOS, tvOS or visionOS, although the symbols may compile.
- Core Bluetooth background modes do not work for iPad apps on macOS.
- Classic support covers Apple's [documented workflow](https://developer.apple.com/documentation/corebluetooth/using-core-bluetooth-classic), not arbitrary profiles.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the authorized app project. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find manager/delegate owners, privacy strings, background modes, flow control, and restoration candidates without altering the app or device. | `python3 scripts/inspect-project.py --root path/to/apple-project --json` |

## Setup

- `NSBluetoothAlwaysUsageDescription` must be in the **built** target's Info.plist or the app crashes on first use. Add `NSBluetoothPeripheralUsageDescription` when deploying below iOS 13.
- Keep the manager in a long-lived owner, not a SwiftUI view value. A `nil` queue delivers callbacks on the main queue.
- Call nothing before `.poweredOn`. Handle `.unauthorized`, `.unsupported`, `.poweredOff` and `.resetting` separately; after a reset, drop all peripherals and services.
- Never subclass a Core Bluetooth class; Apple calls it unsupported.

## Central role

- Keep a strong reference to the `CBPeripheral`. If it is released, its pending connection is cancelled silently.
- `connect` never times out. Run your own timer and call `cancelPeripheralConnection`.
- A second `scanForPeripherals` replaces the first one's settings.
- `retrievePeripherals(withIdentifiers:)` returns known devices, not nearby ones. `retrieveConnectedPeripherals(withServices:)` returns devices connected to the system by any app; you must still connect.
- After `didModifyServices`, the listed services and everything below them are invalid. Discover them again.
- Wait for `didUpdateNotificationStateFor` before treating a subscription as active.

**Reads and notifications share one callback.** `peripheral(_:didUpdateValueFor:error:)` for a characteristic does not say which one it is. `isNotifying` does not tell you, and a mutex or request ID does not help. While subscribed, take values from the subscription, read a separate characteristic, or make replies recognizable in the protocol.

**A timeout does not cancel the operation.** Its callback can still arrive and complete the next request on the same attribute. Keep that route blocked until the callback arrives, or disconnect.

## Flow control

- Write without response: send while `canSendWriteWithoutResponse` is true, then resume in `peripheralIsReady(toSendWriteWithoutResponse:)`. There is no completion or error per write.
- Chunk by `maximumWriteValueLength(for:)`. The value differs by write type.
- Notify: when `updateValue` returns `false`, that chunk was not queued. Keep it and retry it first in `peripheralManagerIsReady(toUpdateSubscribers:)`. `true` means queued, not received.
- Each `CBCentral` has its own `maximumUpdateValueLength`. Use the smallest, or send to each separately.

## Peripheral role

- Add included services before the service that includes them. Wait for `didAdd` before advertising.
- Advertising accepts only the local name and service UUIDs. Other keys, such as manufacturer data, are not supported. In the foreground there are 28 bytes for both, plus 10 in the scan response for the name only; UUIDs that do not fit are visible only to iOS devices scanning for them.
- Create a characteristic with a `nil` value if its value changes. A non-nil value is cached and makes it read-only.
- Answer each read request once, with the value from `request.offset`. Reject an offset past the end.
- `didReceiveWrite` delivers an array that is one unit. Check all entries, then apply all or none, and respond **once, with the first request**.

## Background and ranging

Read [references/background.md](references/background.md) for background modes, Live Activities, restoration, or Channel Sounding.

## Related skills

`ble-protocol-stack` owns schema, caching and L2CAP framing, `ble-throughput` speed, and `android-ble` the Android side.

## Example

`updateValue` accepts chunks 1 and 2 and returns `false` for chunk 3. Do not advance. In `peripheralManagerIsReady(toUpdateSubscribers:)`, send chunk 3 again, then chunk 4.

## Verify

With a fake delegate source, test a notification during a read, a late callback after a timeout, a full queue, and a write batch with one bad entry. On two devices, test Bluetooth off and on, permission denied, peer out of range, and the background cases you claim. Use PacketLogger when the app callbacks and the peer disagree.

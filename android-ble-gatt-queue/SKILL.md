---
name: android-ble-gatt-queue
description: "Serializes Android BluetoothGatt client operations with coroutines. Use for bounded queues, callback races, cancellation, timeouts, stale reconnect events or CCCDs. Don't use for GATT servers."
compatibility: "Targets Android BluetoothGatt through API 37 and kotlinx.coroutines 1.11.0. Prefer API 33+ value-taking writes and value-bearing read/notification callbacks; onCharacteristicWrite/onDescriptorWrite callbacks do not contain written value. API 37 supports Executor-based GATT callbacks. Helper requires Python 3.11+."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://developer.android.com/reference/android/bluetooth/BluetoothGatt"
  sourceVersion: "Android BluetoothGatt API 37.2 reference and AOSP main source read 2027-01-01; kotlinx.coroutines 1.11.0"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T08:23:27+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:17+01:00"
---

# Android BLE GATT Queue

## Purpose

Serialize remote `BluetoothGatt` operations so each finishes, by callback, before the next starts, and so cancellation, timeouts and late callbacks cannot corrupt a later request.

## Prerequisites

- Know who owns the connection, which SDK levels are supported, and the kotlinx.coroutines version (baseline 1.11.0).
- The inspector needs Python 3.11+. Callback ordering needs physical Android devices as well as fakes.

## Limitations

One operation runs at a time; concurrent EATT bearers are out of scope. Neither the inspector nor a fake transport proves platform callback behavior.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the consumer app. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find GATT initiation and callback sites, queue ownership, and timeout/cancellation candidates. | `python3 scripts/inspect-project.py --root path/to/android-project --json` |

## Queue contract

Use one bounded channel, one worker and one in-flight slot per connection. The worker, for each request:

1. Skips it if the caller already cancelled or the connection is retired.
2. Stores the in-flight record (request ID, connection ID, callback kind, target object) **before** calling Android, because the callback can arrive first.
3. Calls Android once. A synchronous rejection fails the request and owes no callback.
4. Waits for the matching callback, with a timeout, before receiving the next request.

Receiving from a channel does not serialize anything by itself: a loop that submits and moves on still overlaps operations. Copy byte arrays when enqueuing. Run callbacks on one serial executor; API 37 takes it in `connectGatt`.

Match callbacks by GATT instance, callback kind and discovered object. UUIDs can repeat, and two identical writes are still two requests. See [callback-matrix.md](references/callback-matrix.md).

## Cancellation and timeout are different

| Event | Queue action |
| --- | --- |
| Caller cancels while queued | Skip the request |
| Caller cancels while in flight | Drop the result, but keep the slot until the callback; Android cannot cancel one GATT operation |
| Timeout | Retire the whole connection: fail queued requests, close the GATT, ignore its late callbacks. Never submit again on it |
| Disconnect, Bluetooth off, permission loss | Same as timeout |
| `onServiceChanged` | Fail queued requests, drop discovered objects, rediscover |

Set timeouts per operation. The first access to a protected attribute needs a longer one: AOSP resubmits the operation itself after an authentication or encryption error and reports nothing until that retry, and any pairing prompt, finishes.

## Traps

- `onCharacteristicWrite` and `onDescriptorWrite` carry no value, even on API 33+. An override with a value parameter is not a platform callback.
- On API 33+, take read results from the callback's `value`, not `characteristic.value`.
- `writeCharacteristic` returning `ERROR_GATT_WRITE_REQUEST_BUSY` means another operation is in flight, so something bypasses the queue. Fix that instead of retrying.
- `setCharacteristicNotification` has no callback. A subscription is ready after the CCCD `onDescriptorWrite`.
- `onCharacteristicChanged` never completes a request. Send it to a separate bounded stream with a stated overflow rule.
- `Channel.UNLIMITED` is unbounded, not unbuffered.
- Fixed delays after connect or discovery are races. Wait for the callback.

Read [composite-operations.md](references/composite-operations.md) for subscriptions and before using reliable write, whose echo check the public API cannot perform.

## Related skills

`android-ble` owns connecting, permissions and MTU policy. `android-ble-gatt-status` owns failures and reconnect policy. `android-ble-gatt-server` owns the server side. Use `ble-throughput` for write pacing and `kotlin-coroutines` for general scope design.

## Example

Two identical writes are queued. The first is accepted but times out. Fail it, retire the connection, and fail the second without submitting it. A late callback from the old GATT must not complete a write on the new connection.

## Verify

With a fake transport and virtual time, test: a callback arriving during submission, synchronous rejection, a callback for another attribute, cancellation on each side of submission, a callback racing the timeout, and disconnect with a full queue. Assert that two operations never overlap and that nothing is submitted after a timeout. On devices, force a stalled peer, a disconnect mid-write and a service change.

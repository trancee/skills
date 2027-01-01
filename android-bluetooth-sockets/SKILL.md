---
name: android-bluetooth-sockets
description: "Builds Android RFCOMM/SPP and LE L2CAP CoC clients and servers. Use for BluetoothSocketSettings, UUID/PSM, framing, blocking calls, cancellation by close or EOF. Don't use for GATT or SCO."
compatibility: "Android BluetoothSocket APIs through API 37.2: RFCOMM since API 5, LE L2CAP CoC since 29, BluetoothSocketException since 34, BluetoothSocketSettings since 36. The inspector needs Python 3.11+ and defusedxml 0.7.1."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "bluetooth-transports"
  source: "https://developer.android.com/reference/android/bluetooth/BluetoothSocket"
  sourceVersion: "Android API 37.2 socket reference and target-37 behavior changes, read 2027-01-01; settings members checked against 37.0 and 37.1 SDK stubs"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T08:45:01+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:00:02+01:00"
---

# Android Bluetooth Sockets

## Purpose

Build and debug Android `BluetoothSocket` clients and servers for RFCOMM/SPP and LE L2CAP CoC: API pairing, blocking calls, cancellation, framing and end-of-stream.

## Prerequisites

- Know both endpoints' transport, service UUID or PSM, and security mode, plus the app's min/compile/target SDK.
- Real transport behavior needs two physical devices. The inspector needs `uv`, or Python 3.11+ with `defusedxml==0.7.1`.

## Limitations

The inspector scans source only. Fakes can prove framing and ownership, but not pairing, interoperability or end-of-stream behavior on a device.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root; `--root` points to the consumer app. Omit `--json` for a text summary.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find socket API pairs, permissions, blocking I/O, framing, and cleanup candidates. | `uv run --script scripts/inspect-project.py --root path/to/android-project --json` |

## Pair the APIs

| Transport | Server | Client | Peers meet by | API |
|---|---|---|---|---|
| RFCOMM | `listenUsingRfcommWithServiceRecord(name, uuid)` | `createRfcommSocketToServiceRecord(uuid)` | same service UUID | 5 |
| LE CoC | `listenUsingL2capChannel()` | `createL2capChannel(psm)` | server's `psm`, sent by the app | 29 |
| Either, by settings | `listenUsingSocketSettings(s)` | `createUsingSocketSettings(s)` | UUID or PSM in the settings | 36 |

RFCOMM (API 10) and LE CoC also have `Insecure` variants. Both ends must use the same security mode. With an insecure socket, authenticate the peer in your own protocol.

`BluetoothSocketSettings` traps:

- Authentication and encryption both default to **false**. Set them explicitly.
- Only `TYPE_RFCOMM` (UUID required) and `TYPE_LE` (client PSM 128–255) are accepted.
- Code or older docs that mention `getDataPath`, `setDataPath` or `DATA_PATH_NO_OFFLOAD` refer to members that the public 37.0 and 37.1 SDKs do not contain.

The LE PSM is assigned at run time and dies with the listening socket, Bluetooth off or app exit. Publish it again each time, for example in a GATT characteristic, over a channel the client can trust.

## Connect and accept

- Call `cancelDiscovery()` before `connect()`; discovery slows or breaks connecting. At target 31+ it needs `BLUETOOTH_SCAN`, not just `BLUETOOTH_CONNECT`.
- Create a new socket for every attempt.
- `accept()` returns a connected socket; never call `connect()` on it. Closing the server socket stops accepting but leaves accepted sockets open.
- RFCOMM allows one client per channel at a time.
- `isConnected` is a snapshot. Only reads and writes show whether the link works.
- On API 34+, catch `BluetoothSocketException` before `IOException` and log its `errorCode`.

## Cancel by closing

`accept`, `connect`, `read` and `write` block. Coroutine cancellation, `withTimeout` and `Dispatchers.IO` do not interrupt them. Close that exact socket from another thread, then join the worker. The resulting `IOException` is expected; keep the original timeout or cancellation as the reported cause. Make close safe to call twice.

## Read and frame

- `read()` returns any number of bytes, unrelated to the peer's writes. Put lengths or delimiters in the protocol, and cap the length before allocating.
- Handle **both** `-1` and `IOException` as the end. Apps targeting API 37 get `-1` from RFCOMM on close or link loss, as LE CoC already does; lower targets may get an exception instead. Code that only catches the exception can spin forever after the target is raised.
- `-1` in the middle of a frame is a truncated message, not a clean end.
- Copy only the bytes read before passing the buffer on, because it is reused.
- Use one reader and one writer. Concurrent writes can interleave frames. Bound the write queue.
- `getMaxTransmitPacketSize()` is a throughput hint, not a message limit.

## Lifetime

Sockets die with the process. Persist peer identity and transfer progress, then open new sockets. `android-ble` owns permissions, foreground services and companion wake-up; they are the same for sockets, except that RFCOMM needs the `android.hardware.bluetooth` feature.

## Related skills

`android-ble-gatt-queue` covers GATT data, `ble-protocol-stack` L2CAP design, `ble-throughput` speed, and `noise-protocol` an encrypted application channel.

## Example

With a two-byte big-endian length, the reads `00 03 41` and `42 43` produce one frame, `41 42 43`. If `read()` returns `-1` between them, report a truncated frame and close; do not deliver `41`.

## Verify

With fake streams, test split and merged frames, an oversized length, end-of-stream inside a frame, and cancellation during each blocking call. On devices, test a wrong UUID, a stale PSM, connecting during discovery, a slow reader, and a peer disconnect with the app's real target SDK.

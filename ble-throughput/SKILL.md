---
name: ble-throughput
description: "Measures BLE throughput and tradeoffs. Use for ATT sizing, PHY/DLE, event timing, backpressure, GATT vs CoC or sniffer analysis. Don't use for Bluetooth Classic, LE Audio or RF certification."
compatibility: "Bluetooth Core 6.3. Intervals below 7.5 ms need negotiated SCI (Core 6.2+). The calculator covers one-direction ATT on uncoded 1M/2M only and needs Python 3.11+."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "bluetooth-transports"
  source: "https://interrupt.memfault.com/blog/ble-throughput-primer"
  sourceVersion: "Bluetooth Core 6.3 (SCI since 6.2); Android BluetoothGatt and Apple Core Bluetooth flow-control references, read 2027-01-01"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T18:55:31+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:03:17+01:00"
---

# BLE Throughput

## Purpose

Find what limits a BLE transfer, using bytes delivered to the receiver, effective link settings and traces. Then choose payload size, transmit window and method with the cost in latency, power and range in view.

## Prerequisites

- Two physical devices, a release-like workload and a receiver that counts useful bytes. An HCI or air capture is needed when app counters cannot show scheduling or retransmissions.
- Python 3.11+ for the calculator.

## Limitations

The calculator gives an upper bound for one-direction ATT on uncoded 1M or 2M. It does not model Coded PHY, EATT, CoC, bidirectional data, retransmissions or host latency. Published phone numbers for MTU, packets per event and interval age quickly; measure instead. HDT (up to 7.5 Mbps) is a draft and not part of Core 6.3.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root. Omit `--json` for a text summary. Use measured effective inputs in place of the sample values.

| Script | Use | Command |
| --- | --- | --- |
| `scripts/calculate.py` | Compare ATT payload alignment, airtime and packet-cap bounds. | `python3 scripts/calculate.py --phy 2m --att-mtu 247 --ll-payload-octets 251 --connection-interval-ms 15 --event-duration-ms 7.5 --packets-per-event 6 --operation notification --json` |

Add `--encrypted` for an encrypted link. `--value-bytes` tests one size. Intervals below 7.5 ms need `--shorter-connection-intervals`; use it only if the link really negotiated Shorter Connection Intervals (SCI).

## Measure

Count useful bytes accepted by the receiver per second, after discovery, security, MTU, data length (DLE), PHY and interval changes have settled. Record **effective** values, not requested ones: PHY per direction, ATT MTU, link-layer (LL) payload, interval, packets per event. Report the spread over repeated runs and the failures, not the best run.

Change one variable at a time. Include weak signal, Wi-Fi or audio activity, and background state if users will meet them.

## Size the payload

A value of `v` bytes needs `ceil((v + 7) / LL payload)` link packets: 3 bytes of ATT and 4 of L2CAP overhead. With a 251-byte LL payload:

| Value | Packets | Note |
|---|---|---|
| 244 | 1, full | needs MTU 247 |
| 245 | 2 | one byte more can slow the transfer |
| 495 | 2, full | needs MTU 498 |
| 512 | 3 | largest value, not the most efficient |

MTU and DLE are separate. A large MTU without DLE still goes out in 27-byte packets; DLE alone does not enlarge a value. Subtract your own header from the aligned size.

## Choose the method

- Stream with notifications (server to client) or write commands (client to server). Indications and write requests cost a round trip each; keep them for control and commit.
- "No response" does not mean unlimited. Keep a bounded window and refill it only on the platform's signal.
- Do not acknowledge every chunk. Use sequence numbers, a final digest and occasional cumulative acknowledgments. The link layer retransmits, but buffers and disconnects can still lose data.
- In the receive callback, copy and queue only. Flash writes or parsing there close connection events.
- L2CAP CoC saves ATT overhead and has credits, but both platforms must support it. Benchmark it; do not assume it wins.

## Platform flow control

| | Apple | Android |
|---|---|---|
| Value size | `maximumWriteValueLength(for:)`, per write type | `onMtuChanged`; Android 14+ asks for 517 once and ignores later requests |
| Write commands | send while `canSendWriteWithoutResponse`; resume in `peripheralIsReady(toSendWriteWithoutResponse:)` | wait for `onCharacteristicWrite`, even without response. It is not a peer acknowledgment |
| Notifications sent | `updateValue` returns `false`: keep the chunk, resume in the ready callback | wait for `onNotificationSent` |
| Link control | chosen by the OS | `CONNECTION_PRIORITY_HIGH` and preferred 2M during the transfer, then back to balanced |

## Radio choices

- The central decides the interval. A shorter one helps only if events were full; otherwise it exposes the same packet cap. A longer interval can stay fast if events are kept full.
- 2M has less range margin. With weak signal, retries can make 1M faster. Coded PHY buys range, not speed.
- SCI (Core 6.2+) allows intervals down to 375 µs, but only if both controllers and both hosts negotiate it. The Core version alone does not prove that.
- Controllers may run encryption, PHY, DLE and interval procedures one at a time. Wait for each result.

## Read a trace

| Seen on air | Meaning |
|---|---|
| Events end early with More Data clear | sender ran out of queued data |
| Events end early with More Data set | peer, controller or buffer limit, or a CRC error |
| Repeated sequence numbers | retransmissions; check signal and PHY |
| Short LL packets under a large MTU | DLE missing, or buffers too small |
| Gap after each value | write requests, indications or app-level stop-and-wait |

An encrypted capture still shows timing, lengths and retries.

## Related skills

`ble-protocol-stack` owns ATT and L2CAP rules, `corebluetooth` Apple code, `android-ble-gatt-queue` Android write ordering, and `android-bluetooth-sockets` CoC sockets.

## Example

The sample command models 244-byte notifications, one link packet each. Airtime allows five per event despite the cap of six: about `81,333 B/s` before app overhead and retries. If the trace shows three per event, find out why events end early; a bigger MTU will not help.

## Verify

Repeat the baseline after each change with the same run count. Check the digest at the receiver, bounded queues, resume after a disconnect, and energy if power matters. Stop when the target is met, or when a trace shows a limit you cannot change.

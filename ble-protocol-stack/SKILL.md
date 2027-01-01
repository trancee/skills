---
name: ble-protocol-stack
description: "Designs BLE interoperability. Use for GAP roles/discovery, GATT schemas/cache/CCCDs, ATT procedures/MTU, EATT or L2CAP CoC. Don't use for Bluetooth Classic, LE Audio, PHY tuning or platform UI."
compatibility: "Bluetooth Core 6.3 host rules, also valid for 6.2. Platforms and controllers expose subsets. The schema validator needs Python 3.11+."
metadata:
  category: "bluetooth"
  author: "Philipp Grosswiler"
  tags: "ble-gatt"
  source: "https://www.bluetooth.com/specifications/specs/core-specification-6-3/"
  sourceVersion: "Bluetooth Core 6.3, Vol 3 Parts A, F and G, read 2027-01-01"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T22:55:25+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:03:17+01:00"
---

# BLE Protocol Stack

## Purpose

Define and check the BLE contract two devices share, independent of platform: advertising and roles, GATT schema and caching, ATT procedures, EATT, and L2CAP credit-based channels. Use it to find which layer owns an interoperability fault.

## Prerequisites

- Know each peer's host, controller, profile and Core version. Python 3.11+ runs the validator.
- Interoperability claims need physical peers, and an HCI or air capture where the platform API hides the wire result.

## Limitations

The validator checks a logical schema. It does not check encoded advertising bytes, a running database or negotiated capabilities. Mobile platforms expose only part of Core: they may create CCCDs themselves and hide EATT scheduling, raw ATT errors or CoC credits.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill root and point to the schema file. Omit `--json` for a text summary. Exit `0` means valid, `1` means schema violations, and `2` means the input could not be read or parsed (or arguments were invalid).

| Script | Use | Command |
| --- | --- | --- |
| `scripts/validate-schema.py` | Check the logical roles, advertising declarations, GATT database and optional L2CAP channels. | `python3 scripts/validate-schema.py path/to/gatt-schema.json --json` |

Start from [assets/gatt-schema.json](assets/gatt-schema.json).

## Contract rules

- Central/peripheral describes the link; client/server describes each GATT procedure. Either device can be client, server or both.
- Legacy advertising and scan response hold 31 bytes each, including two bytes of overhead per AD structure. Keep a legacy advertisement if older scanners matter.
- Names, addresses and RSSI are hints, not identity. Advertising is public and replayable; put no secrets or authorization in it. Put a version byte in custom manufacturer or service data.
- Use 16-bit UUIDs only as [assigned by the SIG](https://www.bluetooth.com/specifications/assigned-numbers). Vendor definitions use 128-bit UUIDs.
- A property says which procedure exists; a permission says who may use it. Define both, and the error returned.
- Each notify or indicate characteristic has one CCCD (`0x2902`), however many bearers exist. Its value is per client: kept for bonded clients, reset to zero for others.
- A value holds at most 512 bytes. Specify byte order, units, range, "no data" value and version. Larger objects need an application transfer protocol.
- Handles belong to one server's current database. Give attributes logical IDs; never ship hard-coded handles.

For prepared writes, caching, EATT or CoC, read [references/wire-rules.md](references/wire-rules.md).

## Diagnose by layer

| Symptom | Look at |
|---|---|
| Found by some scanners only | encoded AD bytes, legacy or extended mode, scan filter, background limits |
| Attribute visible, access fails | property, permission, current link security, offset, and the ATT error |
| No notifications | CCCD value on the server for this client, local registration on the client, change-unaware state |
| Commands silently ignored after a firmware update | client is change-unaware; see caching |
| Indications stop | missing confirmation; one may be outstanding per bearer |
| CoC stalls | credits, unreleased receive buffers, SDU larger than MTU |

## Related skills

- `corebluetooth`: Apple APIs
- `android-ble`, `android-ble-gatt-server`, `android-bluetooth-sockets`: Android APIs
- `ble-throughput`: PHY, intervals and speed
- `noise-protocol`: cryptography above the link

## Example

In `assets/gatt-schema.json`, set `measurement.subscription.cccd` to `explicit` and leave `descriptors` empty. The validator exits `1` with `explicit subscription requires descriptor 0x2902`. Add the descriptor, or keep `stack-managed` if the platform creates it.

## Verify

Test on every claimed platform pair: bonded and unbonded reconnect, a database change while disconnected, values at 0, maximum and maximum + 1 bytes, wrong offsets, and each permission at each security level. Check wire behavior in a capture, not from API success.

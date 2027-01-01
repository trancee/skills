# CCCD and notification details

CCCD UUID: `00002902-0000-1000-8000-00805f9b34fb`. The value is exactly two bytes, little-endian.

| Bytes | Meaning | Requires |
|---|---|---|
| `00 00` | off | nothing |
| `01 00` | notify | `PROPERTY_NOTIFY` |
| `02 00` | indicate | `PROPERTY_INDICATE` |
| `03 00` | both | both properties; the server may reject it |

Reject reserved bits. If you accept `03 00`, send each update one way: notify when no acknowledgment is needed, indicate when it is. Source: [Core 6.3 GATT §3.3.3.3](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/generic-attribute-profile--gatt-.html).

## Persistence

- **Bonded central**: the configuration survives disconnects. Store it by bond and logical attribute if the platform does not restore it. Delete it when the bond is removed or replaced, or the attribute disappears.
- **Unbonded central**: starts at `00 00` on every connection.

Restoring a CCCD does not restore authorization. Recheck that on each connection before sending sensitive values.

## Flow control

Bound each central's queue and state what happens when it is full. If `onNotificationSent` never arrives, reset that device's flow before reusing the slot; otherwise a late callback is credited to the wrong send. Use the payload limit of that central's MTU (MTU − 3), not one global value.

Indication confirmation comes from the peer's Bluetooth stack, not its app. Add a sequence number and acknowledgment when delivery matters.

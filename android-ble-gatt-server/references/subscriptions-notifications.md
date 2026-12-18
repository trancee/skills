# CCCD and outbound updates

CCCD UUID: `00002902-0000-1000-8000-00805f9b34fb`.

Validate the little-endian bit field: `00 00` disables, `01 00` requires `PROPERTY_NOTIFY`, `02 00` requires `PROPERTY_INDICATE`; reserved bits must be zero. [Core 6.3 GATT §3.3.3.3](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/generic-attribute-profile--gatt-.html) permits rejecting `03 00`; if accepting both, select notification where acknowledgment is not required and indication where it is. Do not send both for the same update.

Track active state by server generation + device + characteristic instance, not the shared descriptor. Validate offset, exact two-byte length, link security, and application authorization. Persist settings for bonded peers by bond identity and stable logical attribute if the platform does not restore them; invalidate when the bond is removed/replaced or the attribute no longer exists. Restore configuration independently of per-connection authorization/queues. For unbonded connections, start from zero.

Outbound queue item: monotonic ID, generation, device, characteristic instance, confirm flag, copied bytes, enqueue time, and caller result. Enforce value <= 512 and product/effective-MTU payload policy.

Default to one server-wide in-flight `notifyCharacteristicChanged` operation because `onNotificationSent` lacks characteristic/value/request ID and Android requires waiting before additional notifications. Deepen to per-device concurrency only with deterministic correlation and device/OEM evidence.

API 33+ submission returns `BluetoothStatusCodes.SUCCESS` or an immediate failure. Install in-flight identity before calling. After acceptance, advance only from matching device/generation `onNotificationSent`; evaluate GATT status. On timeout, disconnect/reset the uncertain device/server flow before reusing an ambiguous callback slot.

Notification (`confirm=false`) and indication (`confirm=true`) transport semantics do not prove that the peer application parsed/persisted the value. Add application sequence/ack/replay when delivery matters.

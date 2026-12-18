# Composite operations and unsolicited events

## Subscription

A subscription is one public operation with two internal steps:
1. call `setCharacteristicNotification(characteristic, enabled)` for local routing; fail synchronously if false
2. write CCCD (`0x2902`) using API 33+ `writeDescriptor` with enable-notify, enable-indicate, or disable bytes; await `onDescriptorWrite`

Choose notify versus indicate from characteristic properties/product contract. Mark ready only after descriptor success. If CCCD step fails, disable local routing where possible. On reconnect/service change, rediscover objects and repeat.

`onCharacteristicChanged` is unsolicited. Copy bytes, tag epoch/characteristic instance/time/sequence, and `tryEmit`/`trySend` to a bounded stream. Define overflow: drop-oldest with metric for live telemetry, disconnect/fail for lossless protocols, or backpressure at application protocol—not callback-thread suspension.

## Reliable write

The [callback documentation](https://developer.android.com/reference/android/bluetooth/BluetoothGattCallback#onCharacteristicWrite(android.bluetooth.BluetoothGatt,android.bluetooth.BluetoothGattCharacteristic,int)) calls for comparing the peer's prepare-write echo with the original bytes. There is no public callback value parameter, and [current AOSP `BluetoothGatt`](https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/heads/main/framework/java/android/bluetooth/BluetoothGatt.java) receives the internal echo but does not publish it on the callback characteristic. Neither `GATT_SUCCESS` nor comparing the enqueued bytes against the original request verifies the echo. Expose this feature only on a stack verified to supply it; otherwise use a peer-supported staging/commit protocol or report the capability unsupported.

Where verified, own `beginReliableWrite` -> each write/callback/echo -> `executeReliableWrite` -> `onReliableWriteCompleted` exclusively. Abort on unavailable/mismatched echo, cancellation before execute, or status failure; retire the connection on timeout or uncertain terminal state.

## Discovery/configuration

Service discovery, optional MTU, characteristic lookup, and subscriptions form an explicit readiness workflow. Await real callbacks; fixed sleeps do not prove readiness. Service Changed terminates readiness and invalidates queued discovered objects.

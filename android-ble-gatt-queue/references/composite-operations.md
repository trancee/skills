# Subscriptions and reliable writes

## Subscription

Treat it as one public operation:

1. `setCharacteristicNotification(characteristic, true)`; fail if it returns false.
2. Write the CCCD (`0x2902`) through the queue with the notify, indicate or disable bytes, chosen from the characteristic's properties.
3. Report ready after `onDescriptorWrite` succeeds. If the write fails, call `setCharacteristicNotification(characteristic, false)`.

Repeat after every reconnect or service change, with newly discovered objects.

Copy notification bytes and use `trySend` or `tryEmit` into a bounded stream. Never block the callback. Drop oldest suits live telemetry; a lossless protocol should fail and resynchronize.

## Reliable write

A reliable write is only reliable if the app compares the peer's prepare-write echo with the original bytes, as the [callback documentation](https://developer.android.com/reference/android/bluetooth/BluetoothGattCallback#onCharacteristicWrite(android.bluetooth.BluetoothGatt,android.bluetooth.BluetoothGattCharacteristic,int)) asks. The public API does not expose that echo: [AOSP](https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/heads/main/framework/java/android/bluetooth/BluetoothGatt.java) receives the bytes but passes only the status to the app. Neither `GATT_SUCCESS` nor comparing your own buffer with itself verifies anything.

Prefer a staged write with an explicit commit in the peer's own protocol, or report the feature as unsupported. Where a stack is proven to expose the echo, hold the queue exclusively from `beginReliableWrite` to `onReliableWriteCompleted`, and abort on a mismatch, a failed write or cancellation before execute.

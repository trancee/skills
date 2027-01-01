# GATT operations and their callbacks

Source: [`BluetoothGatt`](https://developer.android.com/reference/android/bluetooth/BluetoothGatt) and [`BluetoothGattCallback`](https://developer.android.com/reference/android/bluetooth/BluetoothGattCallback).

| Operation | Returns | Completes with |
|---|---|---|
| `discoverServices()` | Boolean | `onServicesDiscovered(gatt, status)` |
| `readCharacteristic(c)` | Boolean | API 33+ `onCharacteristicRead(gatt, c, value, status)` |
| `writeCharacteristic(c, value, type)`, API 33+ | `BluetoothStatusCodes` | `onCharacteristicWrite(gatt, c, status)` |
| `readDescriptor(d)` | Boolean | API 33+ `onDescriptorRead(gatt, d, status, value)`; note the argument order |
| `writeDescriptor(d, value)`, API 33+ | `BluetoothStatusCodes` | `onDescriptorWrite(gatt, d, status)` |
| `requestMtu(n)` | Boolean | `onMtuChanged(gatt, mtu, status)` |
| `readRemoteRssi()` | Boolean | `onReadRemoteRssi(gatt, rssi, status)` |
| `executeReliableWrite()` | Boolean | `onReliableWriteCompleted(gatt, status)` |
| `setCharacteristicNotification(c, on)` | Boolean | nothing; follow it with a CCCD write |

`true` or `SUCCESS` means accepted, not finished. Check the callback status separately.

- Write-without-response also reports through `onCharacteristicWrite`. That means the local stack took it, not that the peer received it.
- `onMtuChanged` can arrive without a request, because automatic MTU (API 37) or another client can trigger it.
- `onCharacteristicChanged(gatt, c, value)`, `onServiceChanged`, `onPhyUpdate` and connection callbacks are unsolicited and must not complete a request.

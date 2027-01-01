# Requests and prepared writes

Source: [`BluetoothGattServerCallback`](https://developer.android.com/reference/android/bluetooth/BluetoothGattServerCallback) and [`BluetoothGattServer.sendResponse`](https://developer.android.com/reference/android/bluetooth/BluetoothGattServer#sendResponse(android.bluetooth.BluetoothDevice,int,int,int,byte[])).

## Reads

Take one snapshot of the value, require `0 <= offset <= value.size`, and send the bytes from `offset`. An offset equal to the size is valid and returns no bytes. A value that changes between the chunks of a long read gives the client a mixed result, so keep the snapshot for that client or version the encoding.

Read a CCCD from the requesting central's state.

| Problem | Status |
|---|---|
| offset past the end | `GATT_INVALID_OFFSET` |
| wrong value length | `GATT_INVALID_ATTRIBUTE_LENGTH` |
| property missing | `GATT_READ_NOT_PERMITTED` / `GATT_WRITE_NOT_PERMITTED` |
| link not paired / not encrypted / user not allowed | `GATT_INSUFFICIENT_AUTHENTICATION` / `_ENCRYPTION` / `_AUTHORIZATION` |
| unsupported request | `GATT_REQUEST_NOT_SUPPORTED` |

## Prepared writes

A client uses these for long values and reliable writes. Keep one bounded transaction per central.

On each fragment (`preparedWrite == true`):

1. Copy the bytes and check attribute, security and authorization.
2. Enforce limits on total bytes, fragment count and age. Each fragment has its own request ID, so group by device and attribute.
3. Stage it, then respond with the same offset and value. Reliable-write clients compare that echo.

On `onExecuteWrite`:

- `execute == false`: discard everything and respond with success.
- `execute == true`: assemble each value, reject gaps and overlaps, validate the final values together, then apply all or none. Respond once.

Drop staged data on disconnect, timeout and close. A repeated execute must not commit again. CCCD writes can also be prepared; they take effect only at execute.

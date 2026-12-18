# Central operations and flow control

| Call | Completion/readiness |
|---|---|
| `discoverServices` | `didDiscoverServices` |
| `discoverCharacteristics` | `didDiscoverCharacteristicsFor` |
| `discoverDescriptors` | `didDiscoverDescriptorsFor` |
| `readValue(for: CBCharacteristic)` | `didUpdateValueFor characteristic` |
| `readValue(for: CBDescriptor)` | `didUpdateValueFor descriptor` |
| `writeValue(..., type: .withResponse)` | `didWriteValueFor characteristic` |
| `writeValue(..., type: .withoutResponse)` | no per-write callback; gate on `canSendWriteWithoutResponse`, resume at `peripheralIsReady(toSendWriteWithoutResponse:)` |
| descriptor write | `didWriteValueFor descriptor` |
| `setNotifyValue` | `didUpdateNotificationStateFor`; later values use `didUpdateValueFor characteristic` |
| `readRSSI` | `didReadRSSI` |
| `openL2CAPChannel` | `didOpen` |

Check characteristic properties before selecting `.withResponse`, `.withoutResponse`, notify, or indicate behavior. Core Bluetooth copies data passed to characteristic writes.

Apple's [characteristic `didUpdateValueFor`](https://developer.apple.com/documentation/corebluetooth/cbperipheraldelegate/peripheral(_:didupdatevaluefor:error:)-1xyna) multiplexes reads and notifications/indications with the same arguments. A continuation map or mutex cannot identify the origin. Use the subscription stream as the value source, a separate readable characteristic, or a protocol with distinguishable replies. Do not interpret `isNotifying` as the origin of a particular event.

For `.withResponse`, preserve request identity until callback error/success. For `.withoutResponse`, chunk to `maximumWriteValueLength(for: .withoutResponse)`, submit while `canSendWriteWithoutResponse` remains true, then stop and resume from the readiness delegate. Core Bluetooth provides no delivery error for individual command writes; add sequence/ack/retry at the application protocol when delivery matters.

For local-peripheral notifications, chunk for the smallest target `CBCentral.maximumUpdateValueLength`. `updateValue == false` means Core Bluetooth’s transmit queue is full; retain and retry the same chunk only after `peripheralManagerIsReady(toUpdateSubscribers:)`. A `true` result is accepted for transmission, not peer application acknowledgement.

Bound queues and copy `Data` crossing isolation. Timeout/cancellation does not erase a later delegate event: abandon the caller result but drain the identifiable completion before reusing its callback route, or cancel the connection and wait for its terminal delegate event before reusing it. A new local operation counter cannot distinguish indistinguishable callbacks on the same objects.

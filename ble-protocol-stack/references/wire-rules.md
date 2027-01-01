# ATT, caching and L2CAP rules

From Bluetooth Core 6.3 Vol 3: [ATT](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/attribute-protocol--att-.html), [GATT](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/generic-attribute-profile--gatt-.html), [L2CAP](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/logical-link-control-and-adaptation-protocol-specification.html).

## Requests and bearers

- One request may be outstanding per client, per server, **per bearer**. EATT adds parallel bearers, not ordering between them. Keep operations that depend on each other on one bearer.
- The fixed bearer (CID `0x0004`) exchanges MTU once and uses the smaller value. An EATT bearer takes its MTU from L2CAP signalling; Exchange MTU is not allowed on it.
- A single write or notification carries at most `ATT_MTU - 3` bytes. Other opcodes have different overhead.
- Notifications can be dropped above the link layer. Write commands get no response and no error.

## Prepared writes

- The server keeps **one prepare queue per client, shared by all its bearers**.
- Wait for every Prepare Write response before sending Execute Write. A late prepare can otherwise join the next transaction.
- Execution order between bearers is unspecified. Send ordered prepares on one bearer.
- Ordinary reads and writes ignore the queue. Execute writes the queued values even if the attribute changed meanwhile.
- If Execute fails with an application error or a database change, the queue is cleared and the attributes' state is **undefined**. Read them back.
- The queue is dropped when all the client's bearers are gone, not when one EATT bearer closes.

## Caching

- A database that can change must have Service Changed (`0x2A05`). One that never changes should not.
- Robust Caching requires both Service Changed and Database Hash (`0x2B2A`).
- A server change makes connected clients *change-unaware*. A bonded client that was away reconnects as change-unaware. An unbonded client starts change-aware and must rediscover, or check the hash, before using cached handles.
- While a robust-caching client is change-unaware, the server:
  - answers a request that uses handles with Database Out Of Sync (`0x12`), once per bearer
  - **silently ignores commands**
  - sends no notifications or indications except Service Changed
- To recover, read Database Hash and then send another request. With several bearers, first let all pending requests finish. On a single bearer, confirming Service Changed, or sending another request after the `0x12` error, also works. The server then accepts requests again, but your cached handles are still invalid until you rediscover.
- Service Changed is lost if the client never enabled its indications. Cancel pending work on handles in the changed range.

## L2CAP credit-based channels

| | LE Credit Based | Enhanced Credit Based |
|---|---|---|
| Channels per request | 1 | up to 5 |
| Minimum MTU and MPS | 23 | 64 |

- MPS may be up to 65,533; platforms set lower limits. Dynamic LE CIDs are `0x0040`–`0x007F`, and each side has its own.
- SPSM `0x0001`–`0x007F` is SIG-assigned. `0x0080`–`0x00FF` is dynamic: read it again, usually over GATT, on every connection.
- One credit is one K-frame, not one byte or SDU. At zero, wait. Return credits only when buffers are free.
- Disconnect the channel if an SDU exceeds MTU, a frame exceeds MPS, segments exceed the declared SDU length, or credits overflow 65,535.

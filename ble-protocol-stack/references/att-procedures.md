# ATT procedures and errors

Source: [Bluetooth Core 6.3 ATT](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/attribute-protocol--att-.html) and [GATT procedure mapping](https://www.bluetooth.com/wp-content/uploads/Files/Specification/HTML/Core_v6.3/out/en/host/generic-attribute-profile--gatt-.html).

PDU classes:
- command: no ATT response (Write Command)
- request/response: one outstanding request from each client to a server on each bearer, including EATT
- notification: server update without ATT acknowledgment
- indication/confirmation: confirmed server update

Use procedure-specific payload limits; common Write Command/Request and single Notification/Indication values are `ATT_MTU - 3`. Attribute values cap at 512. Signed write, multiple notification, offsets, prepare writes, and other opcodes have different overhead.

Long reads repeat Read Blob with increasing offsets until completion/error. For long/reliable writes, use one Prepare Write queue per client across all its ATT bearers (Core 6.3 Vol 3 Part F §3.4.6). Stage handle/offset/value in the queue; validate total size, offsets, security and value semantics before Execute Write commits or cancels that queue. Wait for every intended prepare response before sending Execute Write; otherwise unacknowledged prepares may enter a later transaction. If order matters, keep prepares on one bearer: execution order between bearers is unspecified.

CCCD write enables server delivery for that client. Local callback registration alone is insufficient. Notifications can be lost above LL/application buffers; indications serialize on confirmation and are not bulk-stream primitives.

Server validates handle, PDU length, offset, property/procedure support, read/write permission, authentication, authorization, encryption/key size, prepared-write resources, and database awareness. Return the most precise ATT error without leaking protected data.

On bearer loss, retire its pending requests, indications, and callbacks; the shared prepare queue is cleared when all of the client's ATT bearers are lost, not when one EATT bearer closes. Copy callback buffers before platform-owned lifetime ends.

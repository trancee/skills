# Retry policy

| Failure | Default |
|---|---|
| permission missing, Bluetooth off or unsupported, user cancel | wait for that state or the user to change |
| bad address, settings or API use | fail and fix the code |
| pairing rejected, authentication or encryption error | show a user action; do not loop |
| peer at its connection limit | retry slowly, only if the product allows it |
| timeout, congestion, opaque status with a fresh scan result | retry within the budget, after close |
| service or protocol mismatch | fix that stage; reconnecting does not help |
| persistent on every peer | stop, then collect evidence |

- Before each retry, recheck permission, adapter, user intent, and that no other GATT is live.
- Cancel the timer on success, user disconnect, device switch, permission loss, Bluetooth off and owner shutdown.
- A failure callback and a timeout can both fire. Only one may schedule a retry.
- Reset the backoff after the connection has stayed ready for a while, not on the connected callback.
- Do not reuse an executor that was shut down; later retries are rejected.

# Scanning and advertising

Sources: [`BluetoothLeScanner`](https://developer.android.com/reference/android/bluetooth/le/BluetoothLeScanner), [`ScanCallback`](https://developer.android.com/reference/android/bluetooth/le/ScanCallback).

- Keep one scan owner. Stop a scan with the same callback, or the same `PendingIntent`, that started it.
- Unfiltered callback scans stop at screen-off and resume at screen-on. Claims that an OEM also stops filtered scans need evidence from that device.
- Restarting too often is throttled. API 33+ documents `SCAN_FAILED_SCANNING_TOO_FREQUENTLY` (6), but no limit; "5 starts in 30 seconds" is an observed value. Debounce restarts on lifecycle and adapter changes instead of encoding it.
- `SCAN_FAILED_APPLICATION_REGISTRATION_FAILED` (2) usually means duplicate scan owners: stop them, reuse one callback, and back off.
- A `PendingIntent` scan delivers either `EXTRA_LIST_SCAN_RESULT` or `EXTRA_ERROR_CODE`; check the error first.
- No results and no error: check permission, location or `neverForLocation`, the filter bytes, and screen/process state before changing UUIDs.
- Filters save power. They do not authenticate. Parse advertising bytes as untrusted input.
- For advertising, check that the advertiser is non-null, handle every start-failure code, and check encoded size: legacy advertising and scan response hold 31 bytes each.

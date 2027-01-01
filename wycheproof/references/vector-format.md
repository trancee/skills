# Vector format

The schema declared in each file's `schema` field is authoritative. Documentation in the repository's `doc/` directory can be out of date. Never infer a schema from the filename.

## Structure

- Root: `algorithm`, `schema`, `header`, `notes`, `numberOfTests`, `testGroups`. `generatorVersion` is deprecated.
- Group: shared inputs such as keys and sizes, `type`, `tests`, and often `source` with a name and version.
- Case: `tcId`, `comment`, `flags`, `result`, and the inputs and outputs of the operation.
- `notes` at the root explains each flag.

## Encodings

| Schema format | Meaning |
|---|---|
| `HexBytes` | Bytes in hex, always an even number of digits |
| `BigInt` | **Signed** two's-complement big-endian hex. `"ff"` is -1, and positive values can start with `00` |
| `Asn` | Hex bytes that may be **malformed** ASN.1 on purpose |
| `Der` | Hex of valid DER |
| `Pem` | PEM text |

Keep leading zeros, empty values and malformed bytes until the value reaches the API under test.

## Upstream check

In a full checkout, run from the repository root:

```bash
go run ./tools/vectorgen fmt --check 'testvectors_v1/*.json'
go run ./tools/vectorgen lint
```

At the reviewed commit `vectorgen` needs Go 1.27 or later. An error about missing JSON v2 packages means the toolchain is older. Programs that only import the embedded `TestVectors` and `Schemas` need Go 1.26. For older commits read that checkout's `doc/vectorgen.md`.

For a vendored subset, run a JSON Schema validator with all referenced schemas, then `scripts/check-vectors.py`. Each finds errors that the other misses.

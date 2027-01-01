# File shapes

If sources disagree, use the NIST base protocol and algorithm specification for the wire format, and the pinned libacvp source for what that version reads and writes. Based on [libacvp v2.3.3](https://github.com/cisco/libacvp/tree/v2.3.3).

## Protocol message

```json
[
  { "acvVersion": "1.0" },
  { "vsId": 123, "algorithm": "ACVP-AES-CBC", "revision": "1.0", "testGroups": [] }
]
```

The second object can also be a session, a registration, a response or a result. Check its fields before decoding.

## Vector set

```text
vector set: vsId, algorithm, [mode], [revision], [isSample], testGroups[]
  group:    tgId, testType, parameters, tests[]
    case:   tcId, inputs or outputs
```

`tgId` is unique in its vector set. `tcId` is unique in the **whole vector set**, not only in its group. NIST's published `prompt.json` files are bare vector sets without the `acvVersion` array.

## libacvp offline file

```json
[
  {
    "jwt": "<secret>",
    "url": "/acvp/v1/testSessions/123",
    "isSample": false,
    "vectorSetUrls": ["/acvp/v1/testSessions/123/vectorSets/456"]
  },
  { "vsId": 456, "algorithm": "...", "testGroups": [] }
]
```

The first object is session data with a **live token**. The rest are bare vector sets. The response file keeps the same first object, followed by the responses.

**Keep responses in the order of `vectorSetUrls`.** When libacvp 2.3.3 uploads a response file, it sends the nth response to the nth URL and does not compare `vsId` with the URL ([source](https://github.com/cisco/libacvp/blob/v2.3.3/src/acvp.c)). A skipped, sorted or extra vector set is therefore sent to the wrong place. If you cannot answer one set, do not drop it from the middle of the file.

A session-resume file has the same kind of first object. Store both with restrictive permissions and delete them after use.

## Registration

```json
[
  { "acvVersion": "1.0" },
  { "isSample": true, "algorithms": [ { "algorithm": "...", "revision": "...", "prereqVals": [] } ] }
]
```

An entry in `algorithms` describes a capability, not a test. An object with `algorithm` but without `vsId` and `testGroups` is not a vector set.

Value domains mix two forms, sometimes in one array:

```json
[128, 192, { "min": 256, "max": 65536, "increment": 8 }]
```

Model them as a sealed type with its own serializer.

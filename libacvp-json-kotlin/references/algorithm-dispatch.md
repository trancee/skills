# Algorithm revisions and fields

## Find the fields for one algorithm

1. Open the specification from the [NIST supported list](https://pages.nist.gov/ACVP/#supported).
2. Find the `alg_tbl` entry in libacvp's `src/acvp.c`. It gives name, mode, revision and handler.
3. Read that handler, `src/acvp_<algorithm>.c`, for the fields it requires and returns.

A handler shows what one libacvp version accepts. It is not the specification, and other revisions can differ.

## Changes in libacvp 2.3.2 and 2.3.3

Version 2.3.2 changed the default revision of several algorithms ([migration guide](https://github.com/cisco/libacvp/blob/v2.3.3/migration_guide.md#new-in-232)). An application that was not updated still runs: libacvp fills in defaults for newly required capabilities and only logs warnings. The prompts then contain revisions that old models do not know.

| Algorithm | New revision | What changes |
|---|---|---|
| DRBG | `SP800-90Ar1` | Returned bits become a domain; `ctrDRBG` adds `counterFieldLen` |
| LMS sigGen, sigVer | `SP800-208` | Message lengths become a domain, in bits. keyGen stays `1.0` |
| SHAKE | `FIPS202` | A message-length domain replaces `inBit`, `inEmpty`, `outBit`. Byte-aligned messages, no MCT |
| ML-KEM encapDecap | `FIPS203-tr1` | Group `keyFormat`. Seed-format decapsulation has `d` and `z` instead of one key. keyGen stays `FIPS203` |
| ML-DSA sigGen | `FIPS204-tr1` | Group `keyFormat`: seed or expanded private key. keyGen and sigVer stay `FIPS204` |
| HMAC | `2.0` | Explicit message-length domain |

Version 2.3.3 fixes the registration of ML-DSA and SLH-DSA with only the internal interface. Such a registration has no `preHash`, so do not require it in general.

Support old and new revisions as separate codecs. Keep an old codec only while you still read old files.

## Registry

```kotlin
interface VectorSetCodec {
    fun decodeRequest(value: JsonObject): TypedVectorSet
    fun encodeResponse(value: TypedResponse): JsonObject
}

val codecs: Map<VectorCodecKey, VectorSetCodec> = mapOf(
    VectorCodecKey("ACVP-AES-CBC", null, "1.0") to AesCbc10Codec,
    VectorCodecKey("ML-DSA", "sigGen", "FIPS204-tr1") to MlDsaSigGenTr1Codec,
)
```

## Field examples

**AES.** Group: `testType`, `direction`, `keyLen`, and lengths for IV, tag, payload or AAD. Case: `key`, `iv`, `pt` or `ct`, `aad`, `tag`. Model a decryption result as either plaintext or failure, not as two nullable fields.

**Hash and XOF.** `AFT` and `MCT` use `msg` and `len`. XOF groups add `minOutLen` and `maxOutLen`, and `VOT` cases `outLen`. `LDT` cases have a nested `largeMsg` with `content`, `contentLength`, `fullLength` and `expansionTechnique`, with no full message. `fullLength` is in bits and can exceed 17 billion, so generate the message in chunks.

**ML-DSA.** Group: `parameterSet`, `signatureInterface`, `preHash` or `externalMu`, `deterministic`. Case, depending on mode: `seed`, `message` or `mu`, `hashAlg`, `context`, `pk`, `sk`, `rnd`, `signature`. Treat `seed`, `sk` and `rnd` as secrets.

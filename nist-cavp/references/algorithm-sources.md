# NIST vector sources

Start at current landing page; never guessed media URL.

| family | CAVP page |
|---|---|
| AES/TDES: ECB/CBC/CFB/OFB/CTR | [Block Ciphers](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers) |
| CCM/CMAC/GCM/GMAC/XPN/KW/KWP/TKW/XTS | [Block Cipher Modes](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/cavp-testing-block-cipher-modes) |
| SHA-1/2/3/SHAKE | [Secure Hashing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/secure-hashing) |
| HMAC | [Message Authentication](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/message-authentication) |
| DSA/ECDSA/RSA | [Digital Signatures](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/digital-signatures) |
| SP800-108 KBKDF | [Key Derivation](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/key-derivation) |
| SP800-90A DRBG | [Random Number Generators](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/random-number-generators) |
| KAS FFC/ECC/key confirmation | [Key Establishment](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/key-management/key-establishment) |
| ECC-CDH/ECDSA component/SP800-135/RSADP/RSASP1 | [Component Testing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/component-testing) |
| historical | [Retired Testing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/retired-testing) |

Current algorithm/revision -> [ACVP supported index](https://pages.nist.gov/ACVP/#supported) -> algorithm spec. Formal work -> [prerequisites](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/prerequisites). Historical ZIP existence != current approval/support. RECORD revision, landing page, governing doc, retirement/support status.

The current ACVP index marks AES-XTS 1.0 and SHA3-224/256/384/512 1.0 as no longer supported by ACVTS and lists their 2.0 revisions as supported. Do not register the withdrawn revisions for current ACVTS work; retain explicitly identified historical vectors for offline regression without relabeling their revision.

## Public ACVP fixtures, no session

1. SELECT the exact tuple under NIST's [ACVP-Server `gen-val/json-files`](https://github.com/usnistgov/ACVP-Server/tree/c719d09ba78c58c8a2083f0967c23fafb2e088bc/gen-val/json-files); record the commit, paths, and file digests.
2. PAIR `prompt.json` inputs with `expectedResults.json` from the same directory and commit. Check the tuple and IDs before comparing. `registration.json` = capability description; `internalProjection.json` = server-model evidence, not client input; `validation.json` = verdict evidence, not expected output.
3. FOLLOW the exact NIST algorithm spec for fields and comparisons. Public fixture availability proves neither live ACVTS support nor validation.

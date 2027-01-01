# Sources and current revisions

Checked 2027-01-01. The [ACVP supported list](https://pages.nist.gov/ACVP/#supported) is the authority for current algorithms and revisions, and links each specification.

## Public fixtures

Pin [`gen-val/json-files` at `3adf0837`](https://github.com/usnistgov/ACVP-Server/tree/3adf0837732eab0f801b387692b2db2166687208/gen-val/json-files) (2026-12-21). Directories are named `<algorithm>-<mode>-<revision>`.

If a project pins `c719d09ba78c` or earlier, update its `ML-KEM-encapDecap-FIPS203-tr1` and `xofDRBG-SHAKE-256-SP800-90Ar2` fixtures; both were corrected later.

A fixture existing here does not mean the revision is supported on ACVTS.

## Withdrawn from ACVTS

The supported list marks these as no longer supported. Do not register them. Old files remain usable for offline regression under their own revision.

- AES-XTS 1.0 (use 2.0)
- SHA3-224, SHA3-256, SHA3-384 and SHA3-512 1.0 (use 2.0)
- All HMAC 1.0 (use 2.0)
- RSA decryptionPrimitive 1.0
- KDA HKDF, OneStep and TwoStep `Sp800-56Cr1`

AES-GCM-SIV is on Demo only.

## Server release v1.1.0.44

On Demo from 2026-11-23 and Production from 2026-12-11 ([release notes](https://github.com/usnistgov/ACVP-Server/releases/tag/v1.1.0.44)):

- SLH-DSA `FIPS205-tr1` is Demo only until SP 800-230 is final. X-Wing keyGen and encapDecap 1.0 are also Demo only.
- New: xofDRBG SHAKE-256 `SP800-90Ar2`, and the `iut` tweak mode for AES-XTS 2.0.
- ML-KEM encapDecap `FIPS203-tr1` gains a missing `testPassed` and more decapsulation edge cases.
- AES-FF3-1 was removed from Demo. It was never on Production.

## Static CAVP pages

Start from these pages. Do not guess archive URLs.

| Family | Page |
|---|---|
| AES and TDES: ECB, CBC, CFB, OFB, CTR | [Block Ciphers](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/block-ciphers) |
| CCM, CMAC, GCM, GMAC, XPN, KW, KWP, TKW, XTS | [Block Cipher Modes](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/cavp-testing-block-cipher-modes) |
| SHA-1, SHA-2, SHA-3, SHAKE | [Secure Hashing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/secure-hashing) |
| HMAC | [Message Authentication](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/message-authentication) |
| DSA, ECDSA, RSA | [Digital Signatures](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/digital-signatures) |
| SP 800-108 KBKDF | [Key Derivation](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/key-derivation) |
| SP 800-90A DRBG | [Random Number Generators](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/random-number-generators) |
| KAS FFC, ECC, key confirmation | [Key Establishment](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/key-management/key-establishment) |
| ECC-CDH, ECDSA component, SP 800-135, RSADP, RSASP1 | [Component Testing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/component-testing) |
| Historical | [Retired Testing](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/retired-testing) |

Validation also needs the [prerequisite algorithms](https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/prerequisites). A downloadable archive does not prove that an algorithm is still approved.

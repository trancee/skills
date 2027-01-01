---
name: aws-lc
description: "Builds and integrates AWS-LC. Use for CMake, libcrypto/libssl, OpenSSL linkage or providers, cross-compilation, release upgrades and FIPS service indicators. Not for AWS KMS."
compatibility: "Source builds require CMake 3.5+, C/C++ compilers, and preferably Ninja. Go 1.20+ and Perl support full generation/tests and are mandatory for FIPS; ordinary builds can use pre-generated inputs. Windows assembly needs NASM. Provider builds need OpenSSL 3.5+ development headers/libraries. Cross-compilation needs target SDKs/toolchains."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-integration"
  source: "https://github.com/aws/aws-lc"
  sourceVersion: "aws/aws-lc v5.19.0 @ 99ba05918ab9a80159d7404f8aefc2c21fb668ed; FIPS branch v4.4.0; upgrade gates from v5.12.0"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-01T13:40:34+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:58:43+01:00"
---

# AWS-LC

## Purpose

Build, migrate to or verify AWS-LC in a consuming project without replacing the system crypto library.

## Prerequisites

A pinned AWS-LC revision, a target C/C++ toolchain, CMake and a private install prefix. FIPS and the full test suite also need Go and Perl. Provider builds need OpenSSL 3.5+ headers and libraries.

## Limitations

A compatible API, a FIPS build, an approved operation and a CMVP certificate are four separate claims. A successful link or a setter that returns success proves none of them.

## Choose the route

Keep the project's existing pin unless an upgrade is requested. The latest reviewed mainline is [v5.19.0](https://github.com/aws/aws-lc/releases/tag/v5.19.0).

| Need | Read |
|---|---|
| Source build, toolchain flags, cross-compilation | [references/build.md](references/build.md) |
| Link directly, migrate from OpenSSL, upgrade AWS-LC | [references/integration.md](references/integration.md) |
| Keep an OpenSSL 3 application and fetch AWS-LC algorithms | [references/provider.md](references/provider.md) |
| Any FIPS requirement | [references/fips.md](references/fips.md), **before** choosing a revision or compiler |

The FIPS certificates belong to the 2.x, 3.x and 4.x branches. A mainline 5.x build with `-DFIPS=1` is not covered by them.

## Facts that change the outcome

- AWS-LC is not an ABI-compatible replacement for OpenSSL. Recompile every direct and transitive consumer against one header and library set.
- Detect AWS-LC with `OPENSSL_IS_AWSLC`. pkg-config and version macros report the OpenSSL compatibility version `1.1.1`.
- Some OpenSSL setters compile, return success and do nothing. `SSL_CTX_set_security_level` is one. Test the behavior you need, not the return value.
- The v5.19.0 provider serves only SHA-2 digests and RSA/RSA-PSS **key management**. It has no signatures, ciphers, key exchange, KEM or RAND, so it cannot move TLS onto AWS-LC.
- With `?provider=awslc`, OpenSSL silently falls back to another provider for anything AWS-LC does not serve.
- v5.12.0 shrank `EVP_HPKE_KEY` from 4808 to 72 bytes. New headers with an older library can overwrite memory.
- From v5.19.0, AWS-LC ignores jemalloc's `sdallocx` unless compiled with `BORINGSSL_DETECT_SDALLOCX`. Earlier releases can crash, including in FIPS self-tests, when jemalloc is loaded but glibc provides `malloc`.
- v5.19.0 contains SLH-DSA code inside the FIPS module, but with no public API, EVP or TLS support, and it is not an approved service.

## Prove the running consumer

1. Direct linkage: copy [assets/CMakeLists.txt](assets/CMakeLists.txt) and [assets/smoke.c](assets/smoke.c) into a disposable `probe` directory and run:

   ```bash
   cmake -S probe -B probe-build -GNinja \
     -DAWSLC_PREFIX="$AWSLC_PREFIX" -DCMAKE_BUILD_TYPE=Release
   cmake --build probe-build
   ./probe-build/awslc-smoke 0   # expected FIPS_mode(): 0 or 1
   ```

   It checks SHA-256 and AES-GCM known answers and rejection of a modified tag. It does not exercise TLS.
2. Provider: compile [assets/provider-smoke.c](assets/provider-smoke.c) against OpenSSL only. Require `provider=awslc` in its output, then test the algorithm the application really uses.
3. Inspect what the real executable loads. `OPENSSL_VERSION_NUMBER` and build flags are not evidence; `awslc_version_string()` and the resolved library path are.
4. For TLS changes, run a real handshake with the consumer, including an untrusted chain and a wrong hostname.
5. For FIPS, check each operation as described in [references/fips.md](references/fips.md).

If AWS-LC lacks a feature the protocol requires, name the missing feature. Do not weaken certificate checks or switch algorithms to make the port work.

## Examples

- "Move our Linux service from OpenSSL to AWS-LC": build into a private prefix, recompile every libcrypto consumer, run the direct probe, then check the setters the service relies on.
- "Use AWS-LC for TLS through the OpenSSL provider": stop. The provider has no signature, cipher or key-exchange support at v5.19.0, so this needs direct linkage.

## Troubleshooting

- Consumer cannot find `-lcrypto` or `openssl/*.h` in a distribution-packaging install: that mode uses `-lcrypto-awslc` and `include/aws-lc/openssl`. Use those, or enable the OpenSSL shim in the private prefix.
- Symbols missing although headers were found: check cached CMake or pkg-config discovery and static order (`ssl` before `crypto`), then configure a fresh build directory.
- FIPS integrity or self-test failure: keep the artifact and rebuild under the applicable policy. Never ship an integrity-bypass or break-test build.

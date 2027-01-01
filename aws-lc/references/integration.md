# Direct linkage, OpenSSL migration, and upgrades

Sources: v5.19.0 [INCORPORATING.md](https://github.com/aws/aws-lc/blob/v5.19.0/INCORPORATING.md), [PORTING.md](https://github.com/aws/aws-lc/blob/v5.19.0/PORTING.md), and historical v5.12.0 [functionality](https://github.com/aws/aws-lc/blob/v5.12.0/docs/porting/functionality-differences.md)/[configuration](https://github.com/aws/aws-lc/blob/v5.12.0/docs/porting/configuration-differences.md) differences. Resolve stale or inherited prose against the selected headers and consumer behavior.

## 1. Establish one header/library set

1. INVENTORY direct and transitive consumers of `openssl/*.h`, libcrypto/libssl, FFI bindings, plugins, and embedded public structures. Recompile the whole affected graph; AWS-LC is not an ABI-compatible binary replacement for OpenSSL.
2. Ordinary install -> headers at `<prefix>/include/openssl`, libraries `crypto` and `ssl`. Dist package -> headers at `<prefix>/include/aws-lc/openssl`, libraries `crypto-awslc` and `ssl-awslc`. Static order is application objects, ssl, crypto, system thread dependencies.
3. Preserve the project's build convention. If it uses `find_package(OpenSSL)`, pass `OPENSSL_ROOT_DIR` with a private ordinary install or deliberate dist-package shim; inspect actual `OPENSSL_INCLUDE_DIR`, `OPENSSL_CRYPTO_LIBRARY`, and `OPENSSL_SSL_LIBRARY` after configuration. Cached discovery and pkg-config hints can select the system implementation instead.
4. Probe the install with the commands in [SKILL.md](../SKILL.md#prove-the-running-consumer). Dist mode: add `-DAWSLC_DIST_PKG=ON`. Shared Windows: add `-DAWSLC_WINDOWS_SHARED=ON` and supply the matching DLL. Crypto-only builds: drop the asset's ssl discovery and link. The asset uses `NO_DEFAULT_PATH` and an `OPENSSL_IS_AWSLC` check so it cannot fall back to the system library.

## 2. pkg-config and loader boundaries

Ordinary or dist-shim interface:

```bash
export PKG_CONFIG_PATH="$AWSLC_PREFIX/lib/pkgconfig"
cc $(pkg-config --cflags libssl) app.c \
  $(pkg-config --libs --static libssl libcrypto) -o app
```

Native dist interface -> substitute `libssl-awslc` and `libcrypto-awslc`. Shared linking -> omit `--static`; configure an intentional runtime loader path. `PKG_CONFIG_PATH` adds precedence but still permits system modules; inspect the emitted include/library flags. pkg-config's reported `1.1.1` is the OpenSSL compatibility value, not the AWS-LC release identity.

Dist mode installs native `libcrypto-awslc.pc`, `libssl-awslc.pc`, and `aws-lc.pc`. Its optional OpenSSL shim adds unsuffixed library symlinks, `include/openssl`, and `libcrypto.pc`/`libssl.pc`/`openssl.pc`. Shim metadata uses plain `include/` and `-lcrypto`/`-lssl`, not native suffixed flags; shared consumers still record the suffixed SONAME. Without libssl, neither libssl module is installed and `openssl.pc` requires only libcrypto. The shim requires dist mode.

- Linux shared -> inspect `readelf -d app` and loader resolution (`ldd` for trusted local binaries). Require selected-prefix crypto paths/expected SONAMEs and rpath/runpath. An rpath is not proof if a conflicting loaded library interposes symbols.
- macOS shared -> inspect `otool -L` and the actual runtime library identities.
- Static -> crypto libraries may be absent from dynamic dependencies. Use `nm`/link map for AWS-LC-specific symbols, and print `awslc_version_string()` or `OpenSSL_version(OPENSSL_VERSION)` at runtime.
- Distribution packaging enables ELF symbol versioning for shared libraries (current ABI SONAME example `libcrypto-awslc.so.1`, node `AWS_LC_1.0`). Consumers need no extra flags; inspect `readelf -V app`. Later compatible nodes inherit predecessors, but deployment against an older library missing a required node fails. This does not make AWS-LC ABI-compatible with OpenSSL or establish compatibility for arbitrary public-struct layouts/builds.

## 3. Migrate behavior, not just compilation

1. Use `OPENSSL_IS_AWSLC` for implementation branches. Preserve opaque types with accessors and `*_up_ref`; respect `size_t` length/index APIs and range-check narrowing at application boundaries.
2. Do not match on exact OpenSSL function or reason codes; they differ.
3. Search for cipher, group, protocol, verification and security-level setters, and test the behavior each should produce. Known differences: `SSL_CTX_set_security_level` is a no-op, its getter returns zero, FFDH TLS cipher suites are absent, TLS server/DTLS renegotiation is unsupported, and TLS 1.3 post-handshake authentication is not supplied by compatibility setters.
4. System crypto policy is opt-in via `ENABLE_CRYPTO_POLICIES=ON`, best-effort, and overridable by application setters. `SSL_CTX_new` seeds from `/etc/crypto-policies/back-ends/opensslcnf.config`; missing/malformed files and unsupported directives are ignored, and `@SECLEVEL=N` is dropped. It is not strict application-policy enforcement. Supported directives include cipher lists, TLS/DTLS bounds, groups, and signature algorithms.
   Groups/signature lists retain supported algorithms and operator order; `*`/`?` are stripped and `-` removes algorithms from defaults. An empty group list falls back to defaults. An unsupported `MinProtocol` raises the floor to the policy's `MaxProtocol`; a floor older than TLS 1.0 retains the stricter built-in floor. PQ defaults survive policies naming no PQ algorithms; explicit removals stay removed, and removing a hybrid's classical half removes the hybrid. Disable PQ through `AWSLC.PostQuantum = off` in `/etc/crypto-policies/local.d/opensslcnf-awslc.config`, then run `update-crypto-policies`, not by editing its generated backend file. Successful reads are cached per process; failed reads retry on the next context creation. `AWSLC_CRYPTO_POLICY_FILE` selects the file at build time or via a runtime environment override; the environment is ignored for set-uid/set-gid processes. Test the effective policy in a newly started consumer.

## 4. v5.12.0 upgrade gate

Read [the release notes](https://github.com/aws/aws-lc/releases/tag/v5.12.0) and selected [HPKE header](https://github.com/aws/aws-lc/blob/v5.12.0/include/openssl/hpke.h).

- `EVP_HPKE_KEY` now owns heap key material; its 64-bit size shrank from 4808 bytes in v5.9.0–v5.11.0 to 72. **v5.12.0 headers against those older libraries can overwrite the smaller object.** Upgrade headers/libraries/callers together, including FFI layouts.
- Release live material with `EVP_HPKE_KEY_cleanup` before init/generate/copy into the same destination and on completion. Cleanup requires a zeroed or initialized object. Use `EVP_HPKE_KEY_copy` or `EVP_HPKE_KEY_move`; struct assignment/`memcpy` duplicates ownership and can double-free/use-after-free. Move destinations must be zeroed/initialized. `EVP_HPKE_MAX_EXPANDED_PRIVATE_KEY_LENGTH` was removed.
- For AES-XTS, submit one complete data unit per operation. Before processing the next unit on the same cipher context, reinitialize it with a non-NULL key or IV. An all-NULL reinitialization leaves the context used, so another non-empty update fails.
- Reparsing an existing X509 clears `ex_data` and auxiliary metadata and invokes free callbacks; reattach application metadata if needed.
- Restricted RSA-PSS AUTO verification enforces the key's minimum salt length.
- The `SHA256` cipher-list selector matches HMAC-SHA256 suites, no longer AEAD/SHA1 suites; assert the actual negotiated/permitted list if the consumer uses it.
- X509 verification rejects a fixed blocklist of certificate SPKI digests; preserve this rejection rather than bypassing verification for a failing chain.

## 5. v5.15.0 upgrade checks

Read [v5.15.0 release notes](https://github.com/aws/aws-lc/releases/tag/v5.15.0). Where affected, test parser overflow rejection, zero-modulus rejection in `RSA_verify_PKCS1_PSS_mgf1`, ChaCha20-Poly1305 counter-wrap rejection through EVP, CN name constraints at boundary hyphens/trailing dots, and preserved zero-length EVP update behavior. Do not work around the tightened rejection paths by weakening validation.

`AWSLC_API_VERSION` is 38. Consumers of batched SHAKE must review the `SHAKE128_Init_x4` rename and newly exposed batched SHAKE256 against selected headers; do not guess replacement signatures from the release summary.

## 6. v5.16.0–v5.18.0 upgrade checks

- TLS 1.3 tickets default to the server's next `SSL_write`; set `SSL_MODE_FLUSH_TLS13_TICKETS` for OpenSSL-style timing during `SSL_accept`. Assert arrival and resumption with the real client. Count/`SSL_OP_NO_TICKET` behavior still differs; read [PORTING.md](https://github.com/aws/aws-lc/blob/v5.19.0/PORTING.md#tls-13-session-ticket-timing).
- Affected callers: check TLS read handling with custom BIOs (explicit EOF vs retry), PSS salt/PBKDF2 iterations outside `int` range, zero-length digest in `PKCS1_MGF1`, and `PKCS12_set_mac` failure preserving the prior object. Read [v5.16.0](https://github.com/aws/aws-lc/releases/tag/v5.16.0) and [v5.18.0](https://github.com/aws/aws-lc/releases/tag/v5.18.0) release notes.

## 7. v5.19.0 upgrade checks

Source: [release notes](https://github.com/aws/aws-lc/releases/tag/v5.19.0) and the linked pull requests. `AWSLC_API_VERSION` is still 38, so it cannot detect these changes.

- **SSL BIO chains** ([#3782](https://github.com/aws/aws-lc/pull/3782)): `BIO_push` onto an SSL BIO now attaches the transport and replaces any BIOs set with `SSL_set_bio`. `BIO_pop` detaches them and may free the transport; take a reference with `BIO_up_ref` to keep it. A popped SSL BIO cannot send close_notify, so call `SSL_shutdown` first.
- `BIO_do_handshake` is new. `BIO_do_connect` on an SSL BIO now also runs the TLS handshake.
- Custom BIOs now receive `BIO_CTRL_PUSH` and `BIO_CTRL_POP`. `BIO_set_retry_special` now makes `BIO_should_retry` true. A custom transport that uses it without a connect or accept reason now yields `SSL_ERROR_SYSCALL` instead of `SSL_ERROR_WANT_READ`.
- **ML-DSA certificates** ([#3969](https://github.com/aws/aws-lc/pull/3969)): verification now fails with `ASN1_R_WRONG_PUBLIC_KEY_TYPE` if the key's parameter set differs from the signature algorithm. Before, a certificate labeled ML-DSA-87 could be verified with an ML-DSA-44 key. Callers that trust the reported algorithm on older versions need their own check.
- `RSA_check_key` rejects a negative private exponent or one above 16,384 bits ([#3912](https://github.com/aws/aws-lc/pull/3912)).
- A failed HPKE setup now leaves the context empty ([#3885](https://github.com/aws/aws-lc/pull/3885)). Default TLS 1.0 and 1.1 ClientHellos grow by 5 bytes; TLS 1.2 and 1.3 defaults do not change.
- Before v5.19.0, retrying `HMAC_Init_ex` after it rejected a digest could crash ([#3798](https://github.com/aws/aws-lc/pull/3798)).
- The allocator change is described in [build.md](build.md#2-configure-build-install).


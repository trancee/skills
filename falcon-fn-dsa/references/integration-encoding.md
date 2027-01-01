# Library APIs

## c-fn-dsa (`fndsa.h`)

Include only `fndsa.h`. The API was read at `1b858880dcac`; expect changes before 1.0.

```c
uint8_t sk[FNDSA_SIGN_KEY_SIZE(FNDSA_LOGN_512)];
uint8_t vk[FNDSA_VRFY_KEY_SIZE(FNDSA_LOGN_512)];
uint8_t sig[FNDSA_SIGNATURE_SIZE(FNDSA_LOGN_512)];

if (!fndsa_keygen(FNDSA_LOGN_512, sk, vk)) return -1;
size_t n = fndsa_sign(sk, sizeof sk, ctx, ctx_len,
    FNDSA_HASH_ID_RAW, msg, msg_len, sig, sizeof sig);
if (n == 0) return -1;
if (!fndsa_verify(sig, n, vk, sizeof vk, ctx, ctx_len,
    FNDSA_HASH_ID_RAW, msg, msg_len)) return -1;
```

This example was not compiled.

- The context is at most 255 bytes.
- The hash identifier selects the mode. `FNDSA_HASH_ID_RAW` takes the message. `FNDSA_HASH_ID_SHA256` and similar take a hash **that the caller has already computed**. Passing the message there signs the wrong thing without an error.
- `FNDSA_HASH_ID_EXTMU` takes a 64-byte `mu` and **silently ignores the context argument**. Put the context into `mu` with `fndsa_compute_mu`.
- To stream a large message, call `fndsa_compute_mu_start` with your own SHAKE256 callback, add the message, read 64 bytes, then sign with `FNDSA_HASH_ID_EXTMU`.
- `fndsa_sign` with a NULL `sig` returns the needed length and does not sign.
- `fndsa_sign` and `fndsa_verify` accept only the standard degrees. `fndsa_keygen` also accepts weak degrees 2 to 8, so validate `logn` first. The `_weak` functions are for tests.
- The `_seeded` functions are for vectors and for systems without an RNG. Give signing at least 40 fresh random bytes.
- Large buffers go on the stack. For small stacks use the `_temp` functions. Sizes in bytes for 512 and 1024: key generation 11,295 and 22,559; signing 30,239 and 60,447; verification 2,079 and 4,127. A short buffer returns `0`.
- A verify-only build can omit `kgen*.c` and `sign*.c`.

## Falcon v1.2 reference API

- Use `logn` 9 or 10 and the macros for buffer sizes.
- Pass `FALCON_SIG_COMPRESSED`, `FALCON_SIG_PADDED` or `FALCON_SIG_CT` to both signing and verification. Value `0` in verification means "any format" and allows transcoding.
- Padded is the usual choice for fixed-size fields. Compressed needs an explicit length in the protocol. CT also hides the signature value and message hash from timing, but only inside the library.
- The caller seeds the SHAKE256 context used for randomness. Check the result of `shake256_init_prng_from_system()`.
- For streaming, `falcon_sign_start` returns a 40-byte nonce. Use that nonce and hash context for one finish call, and never reuse them.
- Expanded keys depend on the build and alignment. Keep them in memory; do not store or move them between machines.

## Secrets

Besides the signing key, protect seeds, RNG state, the expanded key, the FFT basis, the LDL tree and temporary buffers. Each is enough, or nearly enough, to recover the key.

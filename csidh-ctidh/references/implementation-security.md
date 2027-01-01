# highctidh behavior, timing and faults

Facts about highctidh come from the source and README at `v1.0.2026101300`. They were read, not executed. Upstream calls the library highly experimental and not security reviewed; see [SKILL.md](../SKILL.md).

## API behavior

| Interface | Behavior to handle |
|---|---|
| C `public_key_from_bytes()` | Returns nothing and validates nothing |
| C `validate()` | Rejects `A >= p`, `A = ±2` and curves that are not supersingular. Accepts `A = 0` |
| C `csidh(out, in, priv)` | Validates `in`. On failure returns `false` and fills `out` with random bytes |
| Python `public_key.frombytes()` | Validates and rejects all-zero keys, unless called with `validate=False` |
| Python `csidh()` | Writes the result into its first argument. Upstream marks this API as experimental |
| Python `dh()` | Returns SHAKE256 of the shared curve, as many bytes as a public key. No context or transcript is included |
| Go `PublicKey.FromBytes()` | Validates and rejects all-zero keys with `ErrPublicKeyValidation` |
| Go `NewPublicKey()`, `GroupAction()`, `DeriveSecret()`, `Blind()` | **Panic** on an invalid key. Use `FromBytes` for network input |
| Go `DeriveSecret()` | Returns the raw shared curve, not a derived key |

Randomness:

- A failed system RNG terminates the process with `exit()`. A Go or Python host cannot recover from that.
- The Windows RNG path says in its source: "DO NOT USE THIS FOR ANYTHING SERIOUS AT ALL". Upstream also calls Windows support "extremely experimental".
- A custom RNG callback must write `int32_t` values in host byte order. HKDF output used directly gives different keys on big-endian machines. Use `csidh_private_withrng_bytes`, or `rng_bytes=` in Python, which read little-endian.

## Build choices

- `HIGHCTIDH_PORTABLE=1` is the default and uses the fiat-crypto C backend. Python package installs are the exception: they use optimized code where possible. So C and Python on one machine may run different arithmetic.
- `HIGHCTIDH_PORTABLE=0` selects the assembler backend. The README documents it for x86-64 only.
- Native tuning is opt-in with `CC_MARCH=native`.
- On musl, Go bindings for 1024 and 2048 need a larger stack at build time: `CGO_LDFLAGS=-Wl,-z,stack-size=0x1F40000`. On macOS the README gives `-Wl,-stack_size,0x1F40000`.
- Upstream does not recommend the WebAssembly build for anything.

## Constant-time evidence

In `src/`, plain `make` only builds the library and `make test` runs the functional tests. Neither runs the timing check; use `make timecop` (or `make all`, which includes it). Upstream reports that it passes with gcc and `-O2 -fno-ivopts`, and **fails with `-O1` and with clang 21**. The compiler and flags therefore decide whether the property holds. Record both with any claim, and rerun the check on the exact build you ship.

A pass covers the executed paths on that CPU. It says nothing about power, electromagnetic or fault attacks.

When changing action code, look for secret influence on exponent signs and counts, the choice of real or dummy isogeny, isogeny order, loop counts, point rejection, table indices and error paths. Random sampling must keep the exact exponent distribution; a modulo reduction can bias it.

## Faults and dummy operations

Implementations that hide work with dummy isogenies can leak when an attacker injects faults: a fault in a dummy step leaves the result correct, and a fault in a real step does not. Constant-time code does not prevent this. Related attacks exist without dummies, such as [disorientation faults in CSIDH](https://eprint.iacr.org/2022/1202).

If physical access is in the threat model, prefer a dummy-free construction and test the exact target. A final recomputation check alone can be bypassed or can become the oracle.

## VeluSqrt

Check the degree and kernel preconditions at every call, compare results with the plain isogeny formulas, and repeat the timing and fault review. Benchmark the whole action, because small degrees do not benefit.

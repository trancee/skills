# Implementing the group

Only for writing or auditing a ristretto255 implementation. Follow [RFC 9496](https://www.rfc-editor.org/rfc/rfc9496.html) literally; [ristretto.group](https://ristretto.group/) explains why it works. The RFC had no errata when checked on 2027-01-01.

Start from constant-time Curve25519 field arithmetic and complete extended Edwards operations. Keep Edwards coordinates private.

## Constants

- `p = 2^255 - 19`
- `l = 2^252 + 27742317777372353535851937790883648493`
- Generator: `e2f2ae0a6abc4e71a884a961c500515f58e30b6aa582dd8db6a65945e08d2d76`
- Identity: 32 zero bytes

## Mistakes that vectors may or may not catch

- **Decode** must reject `s >= p`, negative `s` (odd least significant bit), a non-square, negative `t`, and `y = 0`. Do not clear the high bit first.
- **The map does the opposite:** each 32-byte half has its high bit masked before reduction. Sharing one byte-to-field helper for both breaks one of them.
- **The map takes 64 bytes.** Map both halves, then add the results.
- **`SQRT_RATIO_M1`** must return the exact RFC result for zero and for non-squares, not only a flag.
- **Equality** is `x1*y2 == y1*x2` OR `y1*y2 == x1*x2`. Comparing coordinates directly treats equal elements as different.
- **Encoding** must give the same bytes for all equivalent internal points.

## Evidence for a new implementation

- All of RFC 9496 Appendix A, including the `SQRT_RATIO_M1` vectors and the map inputs that collide.
- `(l - 1)P + P = identity`. Do not reduce `l` to zero before the test, or it proves nothing.
- `encode(decode(s)) = s` for every accepted `s`, and arbitrary 32-byte input never panics.
- Differential tests against an independent library, and fuzzing of decode and group operations.
- Inspection of the generated code for branches and table lookups that depend on secrets.

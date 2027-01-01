# Aeneas: Rust to a functional model

Charon turns rustc MIR into LLBC; Aeneas turns LLBC into a model for Lean, F*, Rocq or HOL4. Eurydice (Rust to C) and Scylla (C to Rust) are translators, not verification backends.

Links pin Aeneas `ab0f2177190919e93e9ad19ede397c239ab229eb`, whose Lean library uses Lean 4.36.0.

- **Scope.** Unsafe and concurrent code are out. So are some nested control flow, such as `return` inside nested loops, and some generics over mutable references. Check the [current limits](https://github.com/AeneasVerif/aeneas/blob/ab0f2177190919e93e9ad19ede397c239ab229eb/README.md#targeted-subset-and-current-limitations) first.
- **Pins move together.** Use the Charon commit in `charon-pin`, and the Lean toolchain and library from `backends/lean` of the same Aeneas revision. LLBC from another Charon version is not valid input.
- **Library model bug at this pin.** `Vec::insert` fails with `maximumSizeExceeded` when the index equals the length, although Rust accepts that index. The Lean model is fixed in [AeneasVerif/aeneas#1613](https://github.com/AeneasVerif/aeneas/pull/1613); its author expects the Rocq and F* models to need the same fix.

Build with the [pinned instructions](https://github.com/AeneasVerif/aeneas/blob/ab0f2177190919e93e9ad19ede397c239ab229eb/README.md#installation--build) (OCaml 5 with opam, then `make setup-charon` and `make`, or Nix). Then, with both tools from that checkout:

```bash
charon cargo --preset=aeneas                    # in the Rust crate; writes a .llbc file
bin/aeneas -backend lean path/to/crate.llbc     # in the Aeneas checkout
```

Learn the proof style from the [Lean tutorial](https://github.com/AeneasVerif/aeneas/tree/ab0f2177190919e93e9ad19ede397c239ab229eb/tests/lean/Tutorial).

- Keep handwritten proofs outside generated files. For external definitions, use `-split-files` and write the models in the separate external modules. Those models are trusted, so audit them.
- Successful extraction or a Lean import is not a proof. Require theorems over a model generated from the current source, with reviewed axioms.
- To compare with Vermilion, match the function body, features, preconditions and claim. The [curve25519 case study](https://github.com/ilyasergey/vermilion/tree/7c83bbca96940538eb282a67ca923893e5aa0e06/case-studies/aeneas/curve25519) bridges two different specifications of limb multiplication. It does not show that the toolchains are equivalent.

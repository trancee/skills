# Signing internals and side channels

Use a maintained library unless the project can keep specialist review for every compiler and CPU it supports. The danger is silent: a wrong sampler still produces signatures that verify.

## What must stay exact

- Fresh 40-byte salt or seed for each signing attempt, as the chosen version defines it.
- The SamplerZ distribution, including the number of random bits. Do not replace it with a library normal distribution, rounding or a shorter table.
- The squared-norm check, plus the coefficient limit of the chosen version (2047 or 840).
- Order of floating-point operations, binary64 precision and default rounding.
- In key generation, `fG - gF = q`, invertibility of `f` and the Gram-Schmidt bound. Resample on any failure.

Run the SamplerZ vectors from the Falcon package (`Supporting_Documentation/additional/test-vector-sampler-falcon{512,1024}.txt`) for custom samplers. A statistical test that passes does not prove the distribution is right.

## Compiler and CPU traps

- `-ffast-math`, `-Ofast` and excess x87 precision change results.
- Fused multiply-add changes rounding. Compilers can contract `a*b + c` on their own at ordinary optimization levels; GCC does this by default on targets with FMA. Use `-ffp-contract=off` unless the library says otherwise.
- Floating-point division and square root take variable time on some CPUs. So does integer multiplication on some small cores.
- Native and emulated floating point are separate code paths. At the c-fn-dsa pin, emulated builds had their own missing-function bug. Run vectors for both.
- A compiler upgrade can undo constant-time code. Repeat the timing check on the shipped binary.

If vectors differ between compilers or targets, stop signing with that build. Do not accept "the signature still verifies".

## Claims about constant time

The Falcon reference code says all three formats are constant time with respect to the private key. Only the CT format also protects the signature value and the message hash. Neither statement covers the caller, the RNG, memory allocation or another target. Falcon also has published power and electromagnetic attacks, so embedded use needs its own measurement.

Sources: [Falcon implementation notes](https://falcon-sign.info/falcon.pdf), [constant-time Falcon](https://eprint.iacr.org/2019/893), [isochronous sampling](https://eprint.iacr.org/2019/1411), [Gram-Schmidt leakage](https://eprint.iacr.org/2019/1180)

## After a suspected failure

Treat these as possible key compromise: repeated salts, deterministic signatures, vector mismatches on a deployed build, or exposure of any secret listed in [integration-encoding.md](integration-encoding.md#secrets). Stop signing, keep the binary and build details, and plan to replace the key.

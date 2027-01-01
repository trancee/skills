# Targets and inputs

Sources at v0.30.0: [mutation framework](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/docs/mutation-framework.md), [FuzzTest](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/src/main/java/com/code_intelligence/jazzer/junit/FuzzTest.java), [Lifecycle](https://github.com/CodeIntelligenceTesting/jazzer/blob/v0.30.0/src/main/java/com/code_intelligence/jazzer/junit/Lifecycle.java).

## Invariant

Assert something a real defect would break: a round trip, agreement with an independent implementation, order plus multiplicity, a resource limit or a security property. Do not expect equal bytes after a canonicalizing conversion. Keep assertions outside the `catch` for invalid input.

## Input types

| Signature | Use for | Corpus format |
| --- | --- | --- |
| One `byte[]` | Raw parsers and decoders | Raw bytes; the typed mutators are not used |
| One `FuzzedDataProvider` | Several values taken from bytes | Byte stream; replay needs the same consumption order |
| Typed parameters | Strings, primitives, collections, enums, records, beans, builders, protobuf | Jazzer serialization, not text or JSON |

- Typed parameters support a fixed set of types, not any class.
- Reference types can be `null`. `@NotNull` excludes that; use `constraint = PropertyConstraint.RECURSIVE` for nested types.
- `@InRange`, `@WithUtf8Length`, `@WithSize` and `@Finite` are best effort, so the target must still tolerate other values. `@WithUtf8Length` counts bytes, not characters.
- `@ElementOf` picks from constants. `@ValuePool` takes values from a static `Stream<?>` method or file patterns and also mutates them. Dictionaries work for raw bytes.
- Classes without getters that are built through a constructor may not serialize as `@MethodSource` seeds. Jazzer only warns and ignores the seed.

## Lifecycle

`@FuzzTest` defaults to `PER_TEST`: before-each and after-each hooks do not run per mutation. `Lifecycle.PER_EXECUTION` runs them each time and is slower. Regression mode uses the full lifecycle for each input, so a crash that depends on leftover state may not replay.

## Bundled probes

- `assets/Base64Target.java`: raw input; rejects only invalid Base64 and checks the canonical round trip.
- `assets/SortFuzzTest.java`: `List<Integer>` with seeds; checks order and multiplicity.

They test the setup, not your application.

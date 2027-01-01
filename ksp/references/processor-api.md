# Backing fields and context parameters

Both features are off by default. On KSP 2.3.14 or later use `apiFeatures`; the older registration call is for 2.3.12 and 2.3.13 and is deprecated since 2.3.14.

## Backing fields (since 2.3.12)

After opting in:
- `Resolver.getSymbolsWithAnnotation` returns a `KSBackingField` when the annotation targets a field (previously a `KSProperty`).
- `Resolver.effectiveJavaModifiers` returns fewer modifiers for a `KSPropertyDeclaration` that has a backing field, since JVM-specific annotations attach to the backing field; call it on the property's `KSBackingField` for JVM modifiers.
- Java fields are modeled as properties with backing fields; some modifiers move to the backing field.
- `KSBackingField.property` identifies the owning property; don't substitute the field declaration's name/identity for that property's declaration.

To opt in on 2.3.12, do both steps; one alone is not supported:
1. Create the `SymbolProcessor`, call `environment.registerProcessorForNewFeatures(processor)` exactly once, then return that same instance from the provider. The registration takes the processor, not a no-argument opt-in.
2. Move `KSVisitor` implementations to `KSVisitorNext`; if extending a KSP-provided visitor, extend `KSTopDownVisitor(enableNewFeatures = true)` and override `visitBackingField`.

Sources: [KSP 2.3.12 release](https://github.com/google/ksp/releases/tag/2.3.12), [registration API](https://github.com/google/ksp/blob/a3c38590913b863cc6b73b41d54ff8afa625f642/api/src/main/kotlin/com/google/devtools/ksp/processing/SymbolProcessorEnvironment.kt), [visitor contract](https://github.com/google/ksp/blob/a3c38590913b863cc6b73b41d54ff8afa625f642/api/src/main/kotlin/com/google/devtools/ksp/visitor/KSTopDownVisitor.kt).

## API features and visitors (KSP 2.3.14+)

Override `SymbolProcessor.apiFeatures` with one immutable value initialized when the provider creates the processor. Defaults disable both features. Enable only features the processor handles; to handle both:

```kotlin
import com.google.devtools.ksp.buildApiFeatures

// Inside the SymbolProcessor implementation; initialize once, not in a computed getter.
override val apiFeatures = buildApiFeatures {
    enableBackingFields = true
    enableContextParameters = true
}
```

The builder returns an immutable `ApiFeatures`; its mutable receiver must not escape the builder action. Configuration is per processor, not global. Do not recreate/mutate feature configuration during rounds: changes are not guaranteed to propagate. `SymbolProcessorEnvironment.registerProcessorForNewFeatures` is deprecated in favor of this property; do not combine the old registration recipe with new current-release code.

Pass that same processor `apiFeatures` object to every KSP-provided visitor used by it, for example `KSTopDownVisitor<Unit, Unit>(apiFeatures)`. The Boolean `enableNewFeatures` constructor and no-argument constructor are deprecated; the Boolean constructor configures backing fields only and leaves context parameters disabled. Do not call `buildApiFeatures` separately inside each visitor.

Override `visitBackingField` and `visitContextParameter` when their semantics matter, and call the corresponding `super` method when preserving recursive traversal. `KSTopDownVisitor` traverses property backing fields and function/property context parameters only under their respective flags; calling those visit methods with the feature disabled throws. Its context-parameter visit traverses the parameter's type. The released deprecation text describes moving direct `KSVisitorNext` implementations back to `KSVisitor` as upcoming work, not an already completed removal; do not discard the historical compatibility path prematurely.

Read `KSFunctionDeclaration.contextParameters` and `KSPropertyDeclaration.contextParameters` as `List<KSContextParameter>`, distinct from function value parameters and extension receivers. A `KSContextParameter` is `KSAnnotated`, has nullable `name: KSName?`, and a non-null `type: KSTypeReference`; handle unnamed parameters.

Sources: [feature lifetime](https://github.com/google/ksp/blob/2.3.14/api/src/main/kotlin/com/google/devtools/ksp/ApiFeatures.kt), [visitor](https://github.com/google/ksp/blob/2.3.14/api/src/main/kotlin/com/google/devtools/ksp/visitor/KSTopDownVisitor.kt), [context parameter](https://github.com/google/ksp/blob/2.3.14/api/src/main/kotlin/com/google/devtools/ksp/symbol/KSContextParameter.kt).

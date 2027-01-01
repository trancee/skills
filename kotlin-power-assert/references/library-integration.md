# Assertion libraries and soft assertions

Kotlin 2.4.0+ only. Apply the plugin both to the module that declares the annotated function and to the module that calls it.

```kotlin
import kotlin.powerassert.ExperimentalPowerAssert
import kotlin.powerassert.PowerAssert
import kotlin.powerassert.toDefaultMessage

@OptIn(ExperimentalPowerAssert::class)
@PowerAssert
fun verify(
    condition: Boolean,
    @PowerAssert.Ignore message: String? = null,
) {
    if (!condition) {
        val diagram = PowerAssert.explanation?.toDefaultMessage()
        val parts = listOfNotNull(message, diagram)
        throw AssertionError(parts.joinToString("\n").ifEmpty { "Verification failed" })
    }
}
```

- `toDefaultMessage()` returns only the diagram. Add the caller's message yourself, or it is lost.
- `explanation` is `null` when the caller was compiled without the plugin. Keep the fallback and test both kinds of caller.
- `@PowerAssert.Ignore` works on a parameter or on a class. On a class, every parameter of that type is ignored. Use it for messages, builders and secrets.
- `ExperimentalPowerAssert` has opt-in level `WARNING` (checked at 2.5.0), so a missing opt-in does not fail the build.
- The annotation has BINARY retention. Publish the runtime as a dependency of the library.

## Custom rendering

- `CallExplanation.arguments` is in parameter order. An entry is `null` for implicit, default and ignored arguments.
- `startOffset` is inclusive and `endOffset` exclusive; both index into `source`.
- `toDefaultMessage(render = ...)` changes how single values are printed. Prefer it to a complete custom renderer, because the expression classes can change between releases.

## Soft assertions

Collect failures inside the scope and throw one combined error at the end. Annotate the collecting function with `@PowerAssert`; if you do not own it, add its full name, including the class, to `functions`.

Source: [runtime at 2.5.0](https://github.com/JetBrains/kotlin/tree/v2.5.0/plugins/power-assert/power-assert-runtime/src/commonMain/kotlin/kotlin/powerassert).

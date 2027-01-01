# Spotless formatter selection and order

Gradle and Maven support different formatters and options. Confirm the step exists in the [Gradle guide](https://github.com/diffplug/spotless/tree/main/plugin-gradle) or [Maven guide](https://github.com/diffplug/spotless/tree/main/plugin-maven). Use one primary formatter per language.

## Order

Steps run in the order written, and a later step can undo an earlier one.

1. Refactoring steps such as `cleanthat` go before the primary formatter.
2. `shortenFullyQualifiedTypes` goes before `importOrder`, because it adds imports.
3. A tab conversion goes after a formatter that always writes spaces.
4. `licenseHeader` goes where later steps leave its spacing alone.

## google-java-format 2.0.0

It removes redundant semicolons, empty annotation parentheses, and parentheses around a single lambda parameter. To keep whitespace-only formatting, use Gradle `googleJavaFormat("2.0.0").cleanup(false)` or Maven `<cleanup>false</cleanup>` inside `<googleJavaFormat>`.

`maxLineLength(int)` or `<maxLineLength>` overrides the 100-column limit and needs google-java-format 2.0.0 or later. Both options need Gradle plugin 8.11.0+ or Maven plugin 3.11.0+.

## npm formatters

From Gradle 8.12.0 and Maven 3.12.0, `dependencyOverrides` sets npm `overrides` for Prettier, ESLint and tsfmt. Use it only to control a transitive npm package on purpose.

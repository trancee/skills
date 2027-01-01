# Output and publishing

## HTML styling

- `customAssets` copies files to `<output>/images`. A file with a built-in name, such as `logo-icon.svg`, replaces the built-in.
- `customStyleSheets` named `style.css`, `logo-styles.css` or `prism.css` also replace the built-ins. Use another name to add to them.
- `templatesDir` overrides are fragile, because variables and directives change between releases. Override as little as possible and check again after each upgrade.

## Javadoc JAR

Gradle has no ready-made task. Sources: [HTML](https://kotlinlang.org/docs/dokka-html.html), [Gradle archives](https://kotlinlang.org/docs/dokka-gradle.html#build-javadoc-jar).

Maven Central needs the `javadoc` classifier, not Javadoc-format content, so the HTML output is fine:

```kotlin
val dokkaJavadocJar by tasks.registering(Jar::class) {
    from(tasks.dokkaGeneratePublicationHtml.flatMap { it.outputDirectory })
    archiveClassifier.set("javadoc")
}
```

Attach it to the existing `MavenPublication`. Check that the archive has `index.html` at its root, and publish to a local repository first. `maven-central-publishing` covers the release.

In Maven, use the experimental `dokka:javadocJar`, or the JAR plugin on Dokka's output directory.

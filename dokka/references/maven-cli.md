# Maven and CLI

Sources: [Maven guide](https://kotlinlang.org/docs/dokka-maven.html), [CLI guide](https://kotlinlang.org/docs/dokka-cli.html).

## Maven

```xml
<plugin>
  <groupId>org.jetbrains.dokka</groupId>
  <artifactId>dokka-maven-plugin</artifactId>
  <version>${dokka.version}</version>
  <executions>
    <execution>
      <phase>pre-site</phase>
      <goals><goal>dokka</goal></goals>
    </execution>
  </executions>
</plugin>
```

`./mvnw dokka:dokka` writes to `target/dokka`. An entry under `pluginManagement` alone runs nothing. Other formats need an entry of the same version under `dokkaPlugins`. The Maven names of some options differ from Gradle, such as `outputDir`, `sourceDirectories`, `documentedVisibilities` and `suppressedFiles`.

## CLI

Prefer Gradle or Maven. The CLI needs the source sets and the whole plugin classpath by hand.

- Get `dokka-cli`, `dokka-base` and `analysis-kotlin-symbols` in the same version, plus the HTML runtime dependencies that the CLI guide lists.
- Lists and classpaths are separated by `;`, not `:`. Quote them in a shell.
- `java -jar dokka-cli-<VERSION>.jar -help` lists the options, and `-sourceSet -help` the nested ones.
- For more than a trivial run, pass one JSON file as the only argument:

```json
{
  "outputDir": "./build/dokka/html",
  "sourceSets": [{
    "sourceSetID": {"scopeId": "module", "sourceSetName": "main"},
    "sourceRoots": ["./src/main/kotlin"]
  }],
  "pluginsClasspath": ["./dokka-base.jar", "./analysis-kotlin-symbols.jar"]
}
```

The jar names are placeholders, and the HTML dependencies are missing here.

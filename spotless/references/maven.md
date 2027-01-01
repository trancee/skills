# Spotless Maven integration

Sources: [plugin guide](https://github.com/diffplug/spotless/tree/main/plugin-maven), [changelog](https://github.com/diffplug/spotless/blob/main/plugin-maven/CHANGES.md).

## Version boundaries

| Plugin | Change |
|---|---|
| 2.30.0 and older | For JRE 8. Use 2.46.1 for JRE 11. |
| 3.0.0 | Needs Java 17. `removeWildcardImports` is renamed `forbidWildcardImports`. ktfmt's `manageTrailingCommas` boolean becomes a `TrailingCommaManagementStrategy` enum. |
| 3.1.0 | ktlint below 1.0 is dropped. |
| 3.11.0 | google-java-format 2.0.0 by default. |
| 3.12.0 | Adds `spotless:report` and `<replaceStaticImports>`. Imports used only in `///` comments are kept. |

## Install

```xml
<plugin>
  <groupId>com.diffplug.spotless</groupId>
  <artifactId>spotless-maven-plugin</artifactId>
  <version>3.12.0</version>
  <configuration>
    <formats>
      <format>
        <includes>
          <include>*.md</include>
        </includes>
        <trimTrailingWhitespace/>
        <endWithNewline/>
      </format>
    </formats>
    <java>
      <googleJavaFormat>
        <version>2.0.0</version>
      </googleJavaFormat>
    </java>
  </configuration>
  <executions>
    <execution>
      <goals><goal>check</goal></goals>
    </execution>
  </executions>
</plugin>
```

With that execution, `check` runs in the `verify` phase, so `./mvnw test` and `./mvnw package` do not run it. An entry under `pluginManagement` alone does nothing. Use `help:effective-pom` to confirm each module has the plugin under `build/plugins`.

## Run

- `./mvnw verify` enforces the check; `./mvnw spotless:apply` fixes files.
- `./mvnw spotless:apply -DspotlessFiles='regex,...'` limits the files. The patterns match absolute paths.
- `spotless:report` (3.12.0+) goes under `<reporting>` and runs with `./mvnw site`. It needs Maven Site Plugin 3.12.1 or 3.20.0+, and it does not fail the build.
- `spotless.skip`, `spotless.check.skip` and `spotless.apply.skip` turn enforcement off silently. Look for them in the POM, `.mvn/maven.config` and CI.

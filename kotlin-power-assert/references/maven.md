# Maven setup

Configure `kotlin-maven-plugin` and keep its existing `compile` and `test-compile` executions:

```xml
<plugin>
  <groupId>org.jetbrains.kotlin</groupId>
  <artifactId>kotlin-maven-plugin</artifactId>
  <version>${kotlin.version}</version>
  <configuration>
    <compilerPlugins>
      <plugin>power-assert</plugin>
    </compilerPlugins>
    <pluginOptions>
      <option>power-assert:function=kotlin.assert</option>
      <option>power-assert:function=kotlin.test.assertEquals</option>
    </pluginOptions>
  </configuration>
  <dependencies>
    <dependency>
      <groupId>org.jetbrains.kotlin</groupId>
      <artifactId>kotlin-maven-power-assert</artifactId>
      <version>${kotlin.version}</version>
    </dependency>
  </dependencies>
</plugin>
```

Function names are case-sensitive. The official Maven example contains `kotlin.test.AssertEquals`, which matches nothing.

`compilationFilter` belongs to the Gradle plugin. Code that uses `@PowerAssert` also needs the `org.jetbrains.kotlin:kotlin-power-assert-runtime` dependency.

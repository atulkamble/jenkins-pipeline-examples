# Lab 03 · Java and Maven

**Goal.** Build a small Java app, run JUnit, and publish artifacts in Jenkins.

## Prerequisites and job setup

Use JDK 17 or newer, Maven 3.9.x, and the Jenkins JUnit plugin. Verify `java -version` and `mvn -version` on the Linux agent. Maven needs access to Maven Central or an approved mirror. Use script path `labs/03-java-maven/Jenkinsfile`.

## Build and inspect the outputs

From the repository root:

```bash
cd labs/03-java-maven
mvn -B clean verify
java -jar target/hello-1.0.0.jar
```

Expect one passing test and `Hello, Jenkins!`. The `Hello` class contains the greeting logic and entry point. `HelloTest` verifies the greeting. The POM sets Java 17 as the compilation target, configures the executable JAR manifest, and instruments the tests with JaCoCo.

| Output | Where to find it |
| --- | --- |
| Test report | `target/surefire-reports/` and Jenkins **Test Result** |
| Runnable JAR | `target/hello-1.0.0.jar` and Jenkins **Artifacts** on a successful build |
| Coverage XML | `target/site/jacoco/jacoco.xml`, consumed in lab 04 |

`clean` removes prior Maven outputs. `verify` runs the earlier lifecycle phases, including compilation, tests, and packaging. Jenkins publishes JUnit reports after the stages finish, including when Maven reports a test failure.

If Maven reports an invalid release target, check the JDK shown by `mvn -version`. If Maven cannot resolve a dependency, inspect the agent's Maven mirror or proxy configuration.

Next · [SonarQube](../04-sonarqube/README.md)

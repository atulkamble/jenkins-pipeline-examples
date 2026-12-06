# Lab 04 · SonarQube quality gate

**Goal.** Scan the Java app from lab 03 and use the resulting quality gate as a Jenkins build requirement.

## Configure the integration

1. In SonarQube, create a project with key `jenkins-pipeline-examples`. Generate a token with permission to execute analysis for the project.
2. In Jenkins, install **SonarQube Scanner for Jenkins**. Add the token as a **Secret text** credential, then configure **Manage Jenkins → System → SonarQube servers**. Use the name `SonarQube`, enter the server URL, and select the token credential.
3. Under the SonarQube project's webhooks, add `https://YOUR-JENKINS/sonarqube-webhook/`. Include the trailing slash and any Jenkins URL prefix. The Jenkins agent must reach SonarQube, and SonarQube must reach the Jenkins webhook. If you configure a webhook secret, set the matching secret in Jenkins.
4. Use script path `labs/04-sonarqube/Jenkinsfile`. Ensure the job branch is supported by your SonarQube edition.

## Run and verify

- **Build and analyze** runs `mvn clean verify` on lab 03, creating classes, tests, and the JaCoCo report. The pinned SonarScanner for Maven then submits the analysis using the selected Jenkins SonarQube connection.
- **Quality gate** waits up to 10 minutes. Jenkins fails the build when SonarQube returns a failing gate.
- In SonarQube, open the project and inspect the analysis task, coverage, and quality-gate result. The rules and thresholds come from the quality gate configured on your server.

For HTTP 401 or 403, check the token, its permissions, and the project key. If the gate times out, inspect the SonarQube analysis task and webhook delivery history. For missing coverage, check the JaCoCo XML created by `verify` and the coverage path in lab 03's POM.

[SonarQube Jenkins integration](https://docs.sonarsource.com/sonarqube-server/2026.1/analyzing-source-code/ci-integration/jenkins-integration/pipeline-pause)

Next · [Observability](../05-observability/README.md)

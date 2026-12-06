# Jenkins Pipeline Examples

Five hands-on labs for a Linux Jenkins agent. Run them in order, from checking out a Git commit to triggering an application alert.

| Level | Lab | What a successful run shows |
| --- | --- | --- |
| Basic | [01 · Git](labs/01-git/Jenkinsfile) | Git commit SHA and a message read from the checked-out repository |
| Basic | [02 · Git + Docker](labs/02-git-docker/Jenkinsfile) | An image tagged with the Git SHA and a passing container smoke test |
| Intermediate | [03 · Java + Maven](labs/03-java-maven/Jenkinsfile) | JUnit results, a runnable JAR, and an archived build artifact |
| Intermediate | [04 · SonarQube](labs/04-sonarqube/Jenkinsfile) | Java analysis with JaCoCo coverage and a passing SonarQube quality gate |
| Advanced | [05 · Observability](labs/05-observability/Jenkinsfile) | Application health, Prometheus scraping, Grafana health, and a firing alert received by Alertmanager |

## Set up the Jenkins jobs

1. Use a Linux build agent with Git and a POSIX shell. Install the Pipeline, Git, and JUnit Jenkins plugins. For labs 02 and 05, install Docker and verify the agent account can run `docker info`. Lab 05 also needs Docker Compose v2 and `sha256sum`. Use a dedicated lab agent and run trusted branch code on Docker-enabled agents.
2. For labs 03 and 04, install JDK 17 or newer and Maven 3.9.x on the agent. Run `java -version` and `mvn -version` as the agent account. Allow access to Maven Central or configure a Maven mirror.
3. Create one Jenkins **Pipeline** job per lab. Under **Pipeline**, select **Pipeline script from SCM**, then **Git**. Enter `https://github.com/atulkamble/jenkins-pipeline-examples.git`, set the branch to `*/main`, and use the matching path from the table. For example, lab 01 uses `labs/01-git/Jenkinsfile`. To test changes before they land on main, set the job's branch to the branch containing them.
4. Select **Build Now**. Check **Console Output**, **Test Result**, or **Artifacts**, depending on the lab. In a multi-agent installation, restrict each job to agents with the tools it needs.

## 03 · Run Java and Maven locally

From the repository root:

```bash
cd labs/03-java-maven
mvn -B clean verify
java -jar target/hello-1.0.0.jar
```

Expect `Hello, Jenkins!`. Surefire writes JUnit XML to `target/surefire-reports/`. JaCoCo writes its XML report to `target/site/jacoco/jacoco.xml`.

## 04 · Configure SonarQube

1. On a running SonarQube Server, create a project with key `jenkins-pipeline-examples`. Generate a token with permission to analyze the project.
2. In Jenkins, install **SonarQube Scanner for Jenkins**. Add the token as **Secret text**. Under **Manage Jenkins → System → SonarQube servers**, add a server named `SonarQube` and select that credential.
3. In SonarQube, configure a project webhook at `https://YOUR-JENKINS/sonarqube-webhook/` using your Jenkins URL and the trailing slash. Ensure SonarQube can reach Jenkins and Jenkins can reach SonarQube. If you set a webhook secret, configure the matching secret in the Jenkins SonarQube server settings.
4. Build lab 04. Review the analysis in SonarQube. A failing quality gate fails the build. If the quality-gate stage times out, check the webhook delivery status in SonarQube.

[SonarQube Jenkins quality gate setup](https://docs.sonarsource.com/sonarqube-server/2026.1/analyzing-source-code/ci-integration/jenkins-integration/pipeline-pause)

## 05 · Run the monitoring stack and trigger an alert

The Python app exposes `/health` and `/metrics`. Prometheus scrapes the app and evaluates two rules. Grafana reads Prometheus metrics through a provisioned data source. Alertmanager receives firing alerts so learners can inspect them in its UI. The lab receiver has no external notification integration configured.

From the repository root:

```bash
cd labs/05-observability
docker compose up -d --build
docker compose ps
curl -fsS http://localhost:8081/health
curl -fsS http://localhost:8081/metrics
```

| Open | What to check |
| --- | --- |
| [Grafana](http://localhost:3000) | Sign in with the initial local credentials `admin` / `admin`. Open **Dashboards → Jenkins Labs → Demo App Overview** to see scrape status, request rate, and HTTP 500 responses. |
| [Prometheus targets](http://localhost:9090/targets) | Wait for `demo-app` to show **UP** and allow a second scrape for the rate graphs. |
| [Prometheus alerts](http://localhost:9090/alerts) | Watch rules move through inactive, pending, and firing. |
| [Alertmanager](http://localhost:9093) | Check active alerts after Prometheus sends them. |

Generate traffic after the app target is up:

```bash
for i in 1 2 3 4 5; do
    curl -fsS http://localhost:8081/ >/dev/null
    curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:8081/error
    sleep 2
done
```

- **DemoAppErrors** fires after the increase in HTTP 500 responses holds for 10 seconds. Stop generating errors and watch it resolve once the increase leaves the one-minute window.
- **DemoAppDown** fires after failed scrapes persist for 15 seconds. Run `docker compose stop app`, wait for the alert, then run `docker compose start app` and watch it resolve.

Jenkins uses an isolated Compose project without published host ports. It validates the Prometheus and Alertmanager configuration, exercises the application, checks Grafana health, verifies a scrape, and confirms that `DemoAppErrors` reaches Alertmanager. It removes its Compose containers and volumes on exit.

When finished with your local stack:

```bash
docker compose down
```

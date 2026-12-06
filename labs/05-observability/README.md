# Lab 05 · Application observability

**Goal.** Follow an HTTP request from an instrumented application through Prometheus, Grafana, and Alertmanager.

## Architecture

```mermaid
flowchart LR
    P[Prometheus] -->|Scrapes metrics| A[Python app]
    G[Grafana] -->|Queries metrics| P
    P -->|Sends alerts| M[Alertmanager]
```

| File | Responsibility |
| --- | --- |
| `app.py` | Serves `/`, `/health`, `/metrics`, and a deliberate HTTP 500 route at `/error` |
| `compose.yml` | Runs the app, Prometheus, Grafana, and Alertmanager on one Compose network |
| `compose.override.yml` | Publishes the local lab ports on loopback |
| `prometheus/prometheus.yml` | Scrapes the app every five seconds, loads rules, and points to Alertmanager |
| `prometheus/alerts.yml` | Defines the error and app-down alert conditions |
| `grafana/` | Provisions the Prometheus data source and dashboard |
| `alertmanager.yml` | Routes alerts to the local lab receiver for inspection in the UI |
| `smoke.py` | Verifies the app, monitoring services, a successful scrape, and alert receipt |

## Start the stack

Use Docker with Compose v2. From the repository root:

```bash
cd labs/05-observability
docker compose up -d --build
docker compose ps
curl -fsS http://localhost:8081/health
curl -fsS http://localhost:8081/metrics
```

| UI | Check |
| --- | --- |
| [Prometheus targets](http://localhost:9090/targets) | The `demo-app` target becomes **UP** |
| [Grafana](http://localhost:3000) | Sign in with the initial local credentials `admin` / `admin`. Open **Jenkins Labs → Demo App Overview** |
| [Prometheus alerts](http://localhost:9090/alerts) | Observe inactive, pending, and firing states |
| [Alertmanager](http://localhost:9093) | Inspect received alerts and their severity labels |

## Read the dashboard and test the alerts

| Query | Interpretation |
| --- | --- |
| `up{job="demo-app"}` | Whether the last Prometheus scrape succeeded |
| `sum by (status) (rate(lab_http_requests_total{job="demo-app"}[1m]))` | Average demo requests per second by HTTP status over one minute |
| `increase(lab_http_requests_total{job="demo-app",status="500"}[1m])` | Estimated increase in HTTP 500 responses over one minute, based on scraped samples |

Wait for the app target to be up, then generate traffic:

```bash
for i in 1 2 3 4 5; do
    curl -fsS http://localhost:8081/ >/dev/null
    curl -sS -o /dev/null -w '%{http_code}\n' http://localhost:8081/error
    sleep 2
done
```

**DemoAppErrors** fires after the increase stays above zero for 10 seconds. Stop error traffic and let the one-minute lookback pass to see the rule resolve. Prometheus and Alertmanager evaluate and deliver on separate intervals, so allow a few more seconds for their UIs to reflect changes.

**DemoAppDown** fires after failed scrapes persist for 15 seconds. Run `docker compose stop app`, watch the alert fire, then run `docker compose start app` and confirm that the target returns to **UP** and the rule resolves. The local receiver displays alerts without sending email or chat notifications.

## Run in Jenkins

Use script path `labs/05-observability/Jenkinsfile` on a Linux agent with Docker, Compose v2, and `sha256sum`. The pipeline validates the Compose file and the monitoring configuration, starts a per-build Compose project, runs the smoke checks, and removes the lab containers and volumes on exit. Jenkins uses `compose.yml` explicitly, so the build runs without publishing the local UI ports.

## Troubleshoot and clean up

- For an unavailable UI, run `docker compose ps` and `docker compose logs --tail 80`. Check for local port conflicts if Compose fails to start.
- For an empty dashboard, confirm the Prometheus target is **UP**, generate traffic, then allow at least two scrapes for rate calculations. Grafana connects to Prometheus through `http://prometheus:9090` inside the Compose network.
- If an alert stays inactive, check the target, the expression, and the rule's `for` duration in Prometheus. If it fires in Prometheus, check Alertmanager connectivity and logs.
- Run `docker compose down` to stop the local stack.

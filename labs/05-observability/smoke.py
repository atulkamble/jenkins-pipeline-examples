import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def wait_for(url, check):
    for _ in range(40):
        try:
            with urlopen(url, timeout=2) as response:
                if check(response.read()):
                    return
        except (URLError, TimeoutError):
            pass
        time.sleep(2)
    raise SystemExit(f"Smoke check timed out: {url}")


def target_up(payload):
    results = json.loads(payload)["data"]["result"]
    return any(result["metric"].get("job") == "demo-app" and result["value"][1] == "1"
               for result in results)


if __name__ == "__main__":
    wait_for("http://app:8080/health", lambda body: body == b"ok\n")
    wait_for("http://app:8080/", lambda body: body == b"Hello from Jenkins\n")
    wait_for("http://alertmanager:9093/-/ready", bool)
    wait_for("http://grafana:3000/api/health", lambda body: json.loads(body)["database"] == "ok")
    wait_for("http://prometheus:9090/api/v1/query?query=up", target_up)

    try:
        with urlopen("http://app:8080/error", timeout=2):
            raise SystemExit("Expected an HTTP 500")
    except HTTPError as error:
        if error.code != 500:
            raise

    wait_for("http://app:8080/metrics", lambda body: b'lab_http_requests_total{status="500"} 1' in body)
    wait_for(
        "http://alertmanager:9093/api/v2/alerts",
        lambda body: any(alert["labels"]["alertname"] == "DemoAppErrors"
                         for alert in json.loads(body)),
    )
    print("Application, scrape, Grafana health, and alert delivery checks passed.")

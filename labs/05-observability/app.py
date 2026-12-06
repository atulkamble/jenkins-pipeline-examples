from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock

REQUESTS = Counter({"200": 0, "500": 0})
LOCK = Lock()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, "ok\n")
        elif self.path == "/metrics":
            with LOCK:
                samples = [
                    f'lab_http_requests_total{{status="{status}"}} {count}'
                    for status, count in sorted(REQUESTS.items())
                ]
            self.reply(
                200,
                "\n".join([
                    "# HELP lab_http_requests_total Requests to the demo application.",
                    "# TYPE lab_http_requests_total counter",
                    *samples,
                    "",
                ]),
                "text/plain; version=0.0.4",
            )
        elif self.path in ("/", "/error"):
            status = 500 if self.path == "/error" else 200
            with LOCK:
                REQUESTS[str(status)] += 1
            self.reply(status, "Simulated error\n" if status == 500 else "Hello from Jenkins\n")
        else:
            self.reply(404, "Unknown route\n")

    def reply(self, status, body, content_type="text/plain"):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()

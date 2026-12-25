"""Prometheus metrics and health endpoint shared by the Flask app."""
import os
import time

from flask import Response, g, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests",
                   ["service", "method", "endpoint", "status"])
LATENCY = Histogram("http_request_duration_seconds", "HTTP response time",
                    ["service", "endpoint"],
                    buckets=(.005, .01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10))


def register(app, service):
    @app.before_request
    def start_timer():
        g.started = time.perf_counter()

    @app.after_request
    def record(response):
        if request.endpoint not in ("metrics", "health"):
            endpoint = request.url_rule.rule if request.url_rule else "unmatched"
            REQUESTS.labels(service, request.method, endpoint, response.status_code).inc()
            LATENCY.labels(service, endpoint).observe(time.perf_counter() - g.started)
        return response

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), content_type=CONTENT_TYPE_LATEST)

    @app.get("/health")
    def health():
        return jsonify(status="ok", service=service,
                       version=os.getenv("APP_VERSION", "dev"))

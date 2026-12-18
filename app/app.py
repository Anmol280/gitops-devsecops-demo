import os
import time
from datetime import datetime, timezone
from flask import Flask, Response, jsonify, request
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
ENVIRONMENT = os.getenv("ENVIRONMENT", "local-minikube")

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency in seconds",
    ["endpoint"],
)


@app.before_request
def start_timer():
    request._start_time = time.perf_counter()


@app.after_request
def record_metrics(response):
    endpoint = request.path
    elapsed = time.perf_counter() - getattr(request, "_start_time", time.perf_counter())
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status=str(response.status_code),
    ).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(elapsed)
    return response


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "gitops-devsecops-demo",
        "message": "Hello from Kubernetes via Argo CD GitOps!",
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })


@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "status": "ok",
        "uptime_check": "healthy",
        "version": APP_VERSION,
    }), 200


@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({"status": "alive"}), 200


@app.route("/readyz", methods=["GET"])
def readyz():
    return jsonify({"status": "ready"}), 200


@app.route("/metrics", methods=["GET"])
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))

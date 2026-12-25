import os

import requests
from flask import Flask, Response, jsonify, request

import metrics
from page import PAGE

BACKENDS = {
    "users": os.getenv("USER_SERVICE_URL", "http://user-service:5000"),
    "products": os.getenv("PRODUCT_SERVICE_URL", "http://product-service:5000"),
    "orders": os.getenv("ORDER_SERVICE_URL", "http://order-service:5000"),
}
app = Flask(__name__)
metrics.register(app, "frontend")


@app.get("/")
def index():
    return PAGE.replace("{{VERSION}}", os.getenv("APP_VERSION", "dev"))


@app.route("/api/<resource>", methods=["GET", "POST"])
def api(resource):
    if resource not in BACKENDS:
        return jsonify(error="not found"), 404
    try:
        r = requests.request(request.method, f"{BACKENDS[resource]}/{resource}",
                             json=request.get_json(silent=True) if request.method == "POST" else None,
                             timeout=15)
    except requests.RequestException:
        return jsonify(error=f"{resource} service is unavailable"), 503
    return Response(r.content, r.status_code, content_type=r.headers.get("Content-Type"))

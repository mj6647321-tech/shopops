import random

from locust import HttpUser, between, task


class Shopper(HttpUser):
    wait_time = between(0.3, 0.8)

    def on_start(self):
        # A new connection per request lets the Service spread traffic over new pods.
        self.client.headers["Connection"] = "close"
        self.user_id = None
        r = self.client.post("/api/users", json={
            "name": "Load user", "email": f"load{random.getrandbits(64):x}@example.com"})
        if r.ok:
            self.user_id = r.json()["id"]

    @task(8)
    def browse(self):
        self.client.get("/api/products")

    @task(2)
    def home(self):
        self.client.get("/")

    @task(1)
    def buy(self):
        if self.user_id:
            self.client.post("/api/orders", json={
                "user_id": self.user_id, "product_id": random.randint(1, 4), "quantity": 1})

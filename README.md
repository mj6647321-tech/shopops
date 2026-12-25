# ShopOps

A small store made of four Flask services and PostgreSQL, deployed by a Jenkins pipeline to Kubernetes (Minikube) and monitored with Prometheus and Grafana.

```
Browser -> frontend -> user-service ----> PostgreSQL (PV/PVC)
                    -> product-service -> PostgreSQL
                    -> order-service ---> PostgreSQL
                         |-> user-service (checks the customer)
                         |-> product-service (reserves stock)
```

## 1. Server
Ubuntu 24.04 on EC2, 30 GB disk, at least 2 CPU and 8 GB RAM.

```bash
git clone https://github.com/YOUR_USER/shopops.git
cd shopops
bash scripts/setup-ec2.sh
```

## 2. Jenkins
1. Open `http://EC2_IP:8080`, enter the password the script printed, choose **Install suggested plugins** and create an admin user with a strong password.
2. **Manage Jenkins > Plugins > Available plugins:** install **Docker Pipeline**, and **GitHub** if it is missing.
3. **Manage Jenkins > Credentials > System > Global > Add:** kind *Username with password*, username = DockerHub username, password = DockerHub access token, ID = `dockerhub-creds`.
4. **New Item > Pipeline**, named `shopops`. Tick **GitHub hook trigger for GITScm polling**. Under Pipeline choose *Pipeline script from SCM*, Git, the repository URL, branch `*/main`, script path `Jenkinsfile`.
5. GitHub repository > **Settings > Webhooks > Add:** URL `http://EC2_IP:8080/github-webhook/` (keep the last slash), content type `application/json`, push event.
6. Click **Build Now** once. Later pushes start the pipeline by themselves.

## 3. Addresses
| What | Address |
|---|---|
| App | `http://EC2_IP:30080` |
| Prometheus | `http://EC2_IP:30090` |
| Grafana | `http://EC2_IP:30030`, user `admin` |

## 4. Experiments
Minikube belongs to the `jenkins` user, so switch to it first:

```bash
sudo -H -u jenkins bash
cd /var/lib/jenkins/workspace/shopops

# Grafana password
kubectl -n monitoring get secret grafana-admin -o jsonpath='{.data.password}' | base64 -d; echo

bash scripts/fault-test.sh               # kill a pod, watch recovery
bash scripts/load-test.sh                # about 13 minutes; results in load-results/
kubectl -n shopops get hpa -w            # run in a second terminal during the load test
```

Persistent storage: place an order, run `kubectl -n shopops delete pod -l app=postgres`, then check that the order is still listed.

Rolling update: change some text in `services/frontend/page.py`, push it, and when Jenkins reaches stage 6 run `bash scripts/check-availability.sh 180`. It prints the version being served and counts failed requests. Then run `kubectl -n shopops rollout history deployment/frontend`.

If the replicas do not increase, use more users: `bash scripts/load-test.sh 10 150`.

## 5. Cleanup
Take all screenshots first. Then **Build with Parameters**, tick `RUN_CLEANUP`. The pipeline waits `CLEANUP_DELAY_MINUTES` and then deletes the app, storage, monitoring, containers and local images. Terminate the EC2 server afterwards.

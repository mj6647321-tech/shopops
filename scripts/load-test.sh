#!/usr/bin/env bash
# Normal load, then heavy load without scaling, then heavy load with the HPA.
# Usage: scripts/load-test.sh [normal-users] [heavy-users] [duration]
set -euo pipefail
cd "$(dirname "$0")/.."
NORMAL=${1:-10}; HEAVY=${2:-80}; TIME=${3:-3m}
URL=http://$(minikube ip):30080; OUT=load-results; mkdir -p $OUT
[ -x load/.venv/bin/locust ] || { python3 -m venv load/.venv; load/.venv/bin/pip install -q -r load/requirements.txt; }
run() { # name users
  echo "== $1: $2 users for $TIME"
  load/.venv/bin/locust -f load/locustfile.py --headless --only-summary -H "$URL" -u "$2" -r 5 -t "$TIME" \
    --csv "$OUT/$1" --html "$OUT/$1.html" --exit-code-on-error 0
}
one_replica() {
  kubectl -n shopops delete hpa product-service frontend --ignore-not-found
  kubectl -n shopops scale deployment/product-service deployment/frontend --replicas=1
  sleep 15
}
trap 'kubectl apply -f k8s/60-hpa.yaml; kill ${WATCH:-} 2>/dev/null || true' EXIT
one_replica
run 1-normal "$NORMAL"
run 2-heavy-one-replica "$HEAVY"
sleep 20
kubectl apply -f k8s/60-hpa.yaml
( while true; do date +%T; kubectl -n shopops get hpa --no-headers || true; sleep 10; done ) > $OUT/hpa-timeline.txt & WATCH=$!
run 3-warmup-scaling "$HEAVY"     # replicas are being added during this run
run 4-heavy-with-hpa "$HEAVY"     # measured after scaling
kubectl -n shopops get hpa,pods
echo; echo "== Comparison"
python3 - <<'P'
import csv, glob
print(f"{'run':26}{'requests':>10}{'failed':>8}{'req/s':>8}{'avg ms':>8}{'p95 ms':>8}")
for f in sorted(glob.glob("load-results/*_stats.csv")):
    r = [x for x in csv.DictReader(open(f)) if x["Name"] == "Aggregated"][0]
    print(f"{f[13:-10]:26}{r['Request Count']:>10}{r['Failure Count']:>8}{float(r['Requests/s']):8.1f}{float(r['Average Response Time']):8.0f}{r['95%']:>8}")
P

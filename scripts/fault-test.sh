#!/usr/bin/env bash
# Kills one product-service pod while checking that the app stays available.
set -euo pipefail
cd "$(dirname "$0")"
restore() { kubectl -n shopops patch hpa product-service -p '{"spec":{"minReplicas":1}}'; }
trap restore EXIT
echo "== Two replicas, so one can fail"
kubectl -n shopops patch hpa product-service -p '{"spec":{"minReplicas":2}}'
for _ in $(seq 60); do
  [ "$(kubectl -n shopops get deploy product-service -o jsonpath='{.status.readyReplicas}')" -ge 2 ] 2>/dev/null && break; sleep 2
done
kubectl -n shopops get pods -l app=product-service
bash check-availability.sh 45 & CHECK=$!
sleep 5
POD=$(kubectl -n shopops get pods -l app=product-service -o jsonpath='{.items[0].metadata.name}')
echo "== Killing $POD"
kubectl -n shopops delete pod "$POD" --grace-period=0 --force
kubectl -n shopops get pods -l app=product-service
kubectl -n shopops rollout status deployment/product-service --timeout=120s
echo "== After recovery"
kubectl -n shopops get pods -l app=product-service
wait $CHECK

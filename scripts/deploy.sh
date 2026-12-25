#!/usr/bin/env bash
# Usage: scripts/deploy.sh <dockerhub-user> <image-tag>
set -euo pipefail
REGISTRY=$1; TAG=$2
cd "$(dirname "$0")/.."
rm -rf rendered; mkdir rendered
for f in k8s/*.yaml; do sed "s|__REGISTRY__|$REGISTRY|g; s|__TAG__|$TAG|g" "$f" > "rendered/$(basename "$f")"; done
kubectl apply -f rendered/00-namespace.yaml
if ! kubectl -n shopops get secret shopops-db >/dev/null 2>&1; then
  # Fixed for this lab because the database files outlive the namespace.
  PW=${DB_PASSWORD:-shopops-lab}
  kubectl -n shopops create secret generic shopops-db --from-literal=password="$PW" \
    --from-literal=url="postgresql+psycopg2://shop:$PW@postgres:5432/shop"
fi
kubectl apply -f rendered/
kubectl -n shopops rollout status deployment/postgres --timeout=300s
for d in user-service product-service order-service frontend; do
  kubectl -n shopops rollout status "deployment/$d" --timeout=300s
done
kubectl -n shopops get pods,svc,pvc,hpa -o wide
kubectl get pv

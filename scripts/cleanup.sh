#!/usr/bin/env bash
# Removes the app, its storage, monitoring, containers and local images.
# Minikube and Jenkins stay. Usage: cleanup.sh <dockerhub-user>
set -uo pipefail
cd "$(dirname "$0")/.."
REGISTRY=$1
kubectl delete namespace shopops monitoring --ignore-not-found --timeout=180s
kubectl delete pv shopops-postgres-pv --ignore-not-found --timeout=60s
minikube ssh -- sudo rm -rf /data/shopops-postgres
kubectl delete clusterrole,clusterrolebinding shopops-prometheus shopops-kube-state-metrics --ignore-not-found
REGISTRY=$REGISTRY docker compose -p shopops-test -f docker-compose.test.yml --profile tests down -v --remove-orphans
for name in "$REGISTRY/shopops-user-service" "$REGISTRY/shopops-product-service" "$REGISTRY/shopops-order-service" "$REGISTRY/shopops-frontend" local/shopops-functional-tests; do
  ids=$(docker images -q "$name" | sort -u); [ -z "$ids" ] || docker rmi -f $ids
done
echo "== Remaining"
kubectl get ns; kubectl get pv; docker ps

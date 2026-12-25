#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../monitoring"
kubectl apply -f prometheus.yaml
kubectl -n monitoring create configmap prometheus-config --from-file=prometheus.yml --dry-run=client -o yaml | kubectl apply -f -
kubectl -n monitoring create configmap grafana-dashboards --from-file=shopops-dashboard.json --dry-run=client -o yaml | kubectl apply -f -
if ! kubectl -n monitoring get secret grafana-admin >/dev/null 2>&1; then
  kubectl -n monitoring create secret generic grafana-admin --from-literal=password="$(openssl rand -hex 8)"
fi
kubectl apply -f kube-state-metrics.yaml -f grafana.yaml
for d in prometheus kube-state-metrics grafana; do kubectl -n monitoring rollout status "deployment/$d" --timeout=300s; done
kubectl -n monitoring get pods,svc

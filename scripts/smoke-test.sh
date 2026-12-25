#!/usr/bin/env bash
# Checks every service through the frontend.
set -euo pipefail
URL=${1:-http://$(minikube ip):30080}
for path in / /api/users /api/products /api/orders; do
  curl -fsS --retry 10 --retry-delay 3 --retry-all-errors -o /dev/null -w "%{http_code}  $path\n" "$URL$path"
done

#!/usr/bin/env bash
# Calls the app twice a second and counts failures. Usage: check-availability.sh [seconds]
URL=http://$(minikube ip):30080; END=$((SECONDS + ${1:-120})); ok=0; bad=0
while [ $SECONDS -lt $END ]; do
  if curl -fs -m 5 -o /dev/null "$URL/api/products"; then ok=$((ok+1)); else bad=$((bad+1)); echo "$(date +%T) request failed"; fi
  v=$(curl -fs -m 5 "$URL/" | sed -n 's/.*id="version">\([^<]*\).*/\1/p')
  if [ -n "$v" ] && [ "$v" != "${last:-}" ]; then echo "$(date +%T) serving version $v"; last=$v; fi
  sleep 0.5
done
echo "Successful: $ok   Failed: $bad"

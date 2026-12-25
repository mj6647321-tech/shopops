#!/usr/bin/env bash
# Run once on a new Ubuntu 24.04 EC2 server: bash scripts/setup-ec2.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
sudo apt-get update
sudo apt-get install -y fontconfig openjdk-21-jre git curl ca-certificates python3-venv docker.io docker-compose-v2 docker-buildx
sudo install -d -m 755 /etc/apt/keyrings
curl -fsSL https://pkg.jenkins.io/debian-stable/jenkins.io-2026.key | sudo tee /etc/apt/keyrings/jenkins-keyring.asc >/dev/null
echo "deb [signed-by=/etc/apt/keyrings/jenkins-keyring.asc] https://pkg.jenkins.io/debian-stable binary/" | sudo tee /etc/apt/sources.list.d/jenkins.list >/dev/null
sudo apt-get update
sudo apt-get install -y jenkins
sudo usermod -aG docker jenkins
sudo usermod -aG docker "$USER"

TMP=$(mktemp -d); cd "$TMP"
curl -fsSLO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
sudo install minikube-linux-amd64 /usr/local/bin/minikube
KVER=$(curl -fsSL https://dl.k8s.io/release/stable.txt)
curl -fsSLO "https://dl.k8s.io/release/$KVER/bin/linux/amd64/kubectl"
sudo install kubectl /usr/local/bin/kubectl

sudo systemctl enable --now docker
sudo systemctl restart jenkins

# Minikube belongs to the jenkins user, so the pipeline can reach it.
MEM=$(awk '/MemTotal/ {m=int($2/1024*0.6); print (m>8192?8192:m)}' /proc/meminfo)
sudo -H -u jenkins minikube start --driver=docker --container-runtime=containerd --cpus="$(nproc)" --memory="${MEM}" \
  --ports=30080:30080 --ports=30090:30090 --ports=30030:30030
sudo -H -u jenkins minikube addons enable metrics-server
sudo -H -u jenkins kubectl get nodes
echo; echo "Jenkins first-login password:"
for _ in $(seq 60); do sudo test -f /var/lib/jenkins/secrets/initialAdminPassword && break; sleep 2; done
sudo cat /var/lib/jenkins/secrets/initialAdminPassword

# KubeGuard AI – Intelligent Kubernetes Monitoring & Self-Healing System

KubeGuard AI is a scalable, modular, startup-level SaaS-ready architecture that monitors Kubernetes workloads, detects anomalies using Machine Learning (Isolation Forest), and automatically performs recovery actions such as scaling or restarting pods.

## 🎯 Architecture

The system consists of the following microservices:
1. **API Service (`/api`)**: The central FastAPI control plane that exposes endpoints for metrics, anomalies, and healing history. Includes a Slack Webhook notifier.
2. **ML Engine (`/ml_engine`)**: A Python-based service utilizing `scikit-learn`'s Isolation Forest model to ingest historical cluster metrics and output an anomaly score.
3. **Healing Service (`/healing_service`)**: A module running the `kubernetes` Python client to perform authorized K8s actions (restarting pods, scaling deployments) securely.
4. **Monitoring Stack (Native / Prometheus)**: Exposed endpoints allow Prometheus and Grafana integration to scrape and visualize trends and anomalies.

## 📦 Folder Structure

```
d:/KubeGuard AI/
├── api/                        # Backend FastAPI service
├── ml_engine/                  # Isolation Forest AI anomaly detector
├── healing_service/            # Kubernetes generic Python client API
├── k8s/                        # Full Kubernetes Manifests (Deployments, Services, RBAC, HPA, ConfigMaps)
├── .github/workflows/          # GitHub Actions CI/CD Pipeline
└── README.md                   # You are here
```

## 🚀 Deployment Guide

### Prerequisites
- Docker & Docker Compose (for local building)
- Kubernetes Cluster (Minikube, EKS, GKE, AKS, etc.)
- kubectl configured for your target cluster

### 1. Build & Push Docker Images
*Note: The GitHub Actions pipeline automates this step if you wire up your GitHub repo with Docker Hub secrets.*
If building manually:
```bash
docker build -t yourdockerhub/kubeguard-api:latest ./api
docker build -t yourdockerhub/kubeguard-ml-engine:latest ./ml_engine
docker build -t yourdockerhub/kubeguard-healing-service:latest ./healing_service

docker push yourdockerhub/kubeguard-api:latest
docker push yourdockerhub/kubeguard-ml-engine:latest
docker push yourdockerhub/kubeguard-healing-service:latest
```
*(Update the K8s image specifications in the `k8s/` folder if you use your own repository.)*

### 2. Apply Kubernetes Manifests
Deploy the ConfigMap, the three services, and the Horizontal Pod Autoscaler into your current Kubernetes context:
```bash
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/api-deployment.yaml
kubectl apply -f k8s/ml-engine-deployment.yaml
kubectl apply -f k8s/healing-deployment.yaml
kubectl apply -f k8s/prometheus-config.yaml
kubectl apply -f k8s/hpa.yaml
```

### 3. Verify Deployment
Check that all pods are up and running:
```bash
kubectl get pods
```

Check the endpoints:
```bash
# Port-forward the main API
kubectl port-forward service/kubeguard-api-service 8000:80
```
Open `http://localhost:8000/docs` to interact with the KubeGuard AI API using the Swagger UI.

### 4. Setting up Alerts (Slack)
Update the `SLACK_WEBHOOK_URL` in `k8s/configmap.yaml` with your actual Slack incoming webhook URL before applying it.

## 📊 Endpoints Overview
- `GET /health`
- `GET /metrics`
- `GET /anomalies`
- `GET /healing-history`
- `POST /scale`
- `POST /restart`
- `POST /retrain-model`

*(For exact payload signatures, consult the Swagger OpenAPI endpoints at `/docs`)*

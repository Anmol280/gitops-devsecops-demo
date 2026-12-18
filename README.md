# Zero-Touch GitOps & DevSecOps Pipeline (Minikube + GitHub Actions + Trivy + Argo CD)

A production-style cloud-native microservice deployed on Kubernetes using **GitOps (Argo CD)** and **DevSecOps (GitHub Actions + Trivy)**, complete with `/metrics` instrumentation and `HorizontalPodAutoscaler`.

## Architecture Flow

```text
Developer Push (GitHub)
   └── GitHub Actions CI
         ├── Unit Tests (pytest)
         ├── Multi-Stage Docker Build (non-root)
         ├── Trivy CVE Security Scan (blocks CRITICAL/HIGH)
         └── Push Image to GHCR (SHA tag + latest)

Argo CD (inside Minikube)
   └── Watches k8s/ folder in Git
         └── Auto-Syncs & Self-Heals Namespace, ConfigMap, Deployment, Service, HPA
```

## Quick Setup
## Live Deployment & Verification

### Argo CD Dashboard (Synced & Healthy)
![Argo CD Synced and Healthy](docs/images/argocd-healthy.png)

### Live API Response (Minikube)
![Live JSON Response](docs/images/live-api-response.png)

### 1. Local Docker Test (Optional quick check)
```bash
docker build -t gitops-devsecops-demo:local .
docker run -p 8080:8080 gitops-devsecops-demo:local
# Test: curl http://localhost:8080/api/status
# Metrics: curl http://localhost:8080/metrics
```

### 2. Push to GitHub
Create a **public** repository named `gitops-devsecops-demo` under `Anmol280`, then run:
```bash
git init
git add .
git commit -m "feat: initial gitops devsecops pipeline"
git branch -M main
git remote add origin https://github.com/Anmol280/gitops-devsecops-demo.git
git push -u origin main
```

### 3. Start Minikube & Install Argo CD
```bash
minikube start --driver=docker --cpus=2 --memory=4096
minikube addons enable metrics-server
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait --for=condition=available --timeout=180s deployment/argocd-server -n argocd
```

### 4. Connect Argo CD to your Git Repo
```bash
kubectl apply -f argocd/application.yaml
```

### 5. Access Argo CD UI & Your App
```bash
# Get Argo CD admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo

# Port-forward Argo CD UI (open https://localhost:8081)
kubectl port-forward svc/argocd-server -n argocd 8081:443

# In another terminal, access your microservice
minikube service demo-api-svc -n devsecops-demo
```

## Self-Healing & GitOps Demo
1. Change `replicas: 2` to `replicas: 4` in `k8s/deployment.yaml` and push to `main`.
2. Watch Argo CD auto-sync and scale pods without running `kubectl apply`.
3. Manually delete a pod (`kubectl delete pod <pod-name> -n devsecops-demo`) and watch Kubernetes/Argo CD recreate it immediately.

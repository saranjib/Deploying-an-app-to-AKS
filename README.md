# Deploying an app to AKS using Azure DevOps & Azure Cloud Shell
A GitHub-ready sample project that follows the supplied architecture: a Dockerized online exam portal is pulled from Docker Hub and runs as four Kubernetes Pods on Azure Kubernetes Service. A Kubernetes `LoadBalancer` Service exposes the application on port **80** and forwards traffic to container port **3000**.

## Architecture

```

## 1. Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python app/app.py
```

Open `http://localhost:3000`. Health endpoint: `http://localhost:3000/health`.

## 2. Build and push the image to Docker Hub

Sign in to Docker Hub, then run:

```bash
docker login
docker build -t DOCKERHUB_USERNAME/online-exam-portal:1.0.0 .
docker push DOCKERHUB_USERNAME/online-exam-portal:1.0.0
```

Replace `DOCKERHUB_USERNAME` with your actual Docker Hub username.

## 3. Create the AKS cluster with Terraform

```bash
az login
az account set --subscription "<YOUR_SUBSCRIPTION_ID>"

cd terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` and set your subscription ID. Then:

```bash
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

The sample defaults to Central India, two `Standard_B2s` nodes, and a small demo cluster. VM availability and quota vary by subscription and region; if Azure rejects the VM size, choose a supported size in `terraform.tfvars`. Azure resources incur charges while running.

## 4. Connect kubectl to AKS

Run the command printed by Terraform, or:

```bash
az aks get-credentials \
  --resource-group rg-online-exam-aks \
  --name aks-online-exam

kubectl get nodes
```

## 5. Update the Docker Hub image name

Edit `kubernetes/deployment.yaml` and replace:

```yaml
image: DOCKERHUB_USERNAME/online-exam-portal:1.0.0
```

with your published image name.

## 6. Deploy the application

From the repository root:

```bash
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
```

Wait for the external IP:

```bash
kubectl get pods -n online-exam
kubectl get service online-exam-service -n online-exam --watch
```

When `EXTERNAL-IP` changes from `<pending>` to an IP address, open:

```text
http://<EXTERNAL-IP>
```

The portal contains a five-question sample quiz. It is a learning demo and does not persist candidates, scores, or exam records.

## 7. Optional: enable pod autoscaling

Metrics Server is normally available on AKS. Apply the Horizontal Pod Autoscaler:

```bash
kubectl apply -f kubernetes/hpa.yaml
kubectl get hpa -n online-exam
```

The HPA scales between 2 and 8 Pods when average CPU utilization exceeds the configured 70% target. It does not replace cluster node autoscaling.

## Useful troubleshooting

```bash
kubectl get all -n online-exam
kubectl describe deployment online-exam -n online-exam
kubectl logs deployment/online-exam -n online-exam
kubectl describe service online-exam-service -n online-exam
```

- `ImagePullBackOff`: check the Docker Hub image name, tag, and repository visibility.
- `EXTERNAL-IP` pending: wait a few minutes and inspect the Service events; confirm Azure quota and permissions.
- Pods not ready: inspect logs and readiness probe events.
- Terraform VM size error: select a VM size available in your chosen region and subscription.

## Cleanup

Delete Kubernetes resources and the Azure infrastructure to stop ongoing charges:

```bash
kubectl delete namespace online-exam
cd terraform
terraform destroy
```

## GitHub Actions (optional)

The included workflow builds and pushes the image when application files change on `main`. Add these repository Actions secrets:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (use a Docker Hub access token, not your account password)

The workflow publishes `DOCKERHUB_USERNAME/online-exam-portal:1.0.0`. Update the image reference in the Kubernetes Deployment to match your username.

## Notes and scope

This is a portfolio/learning implementation of the supplied diagram, not a production exam platform. Before production use, add identity and role-based access, a database for users/questions/results, exam session controls, secure secret management, TLS/Ingress or a custom domain, network restrictions, backups, monitoring, and a formal security review.



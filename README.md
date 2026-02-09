# Python UI App on Kubernetes (kind)

This project demonstrates how to:

-   Build a Python UI application
-   Dockerize it
-   Deploy it to Kubernetes using kind
-   Expose it externally
-   Debug common networking issues

The UI is built using Streamlit and runs inside a Kubernetes pod.

------------------------------------------------------------------------

## Project Structure

    python-ui-app/
    ├── app.py
    ├── requirements.txt
    ├── Dockerfile
    ├── kind-config.yaml
    └── k8s/
        ├── deployment.yaml
        └── service.yaml

------------------------------------------------------------------------

## Application Code

### app.py

``` python
import streamlit as st

st.title("Python UI App in Kubernetes")
st.write("Hello from Docker + kind + Kubernetes")

name = st.text_input("Enter your name:")
if name:
    st.success(f"Welcome {name}!")
```

### requirements.txt

    streamlit

------------------------------------------------------------------------

## Docker Setup

Build image:

    docker build -t python-ui:latest .

------------------------------------------------------------------------

## kind Cluster Setup

kind runs Kubernetes inside Docker. To expose NodePort externally, we
map container ports to the host.

### kind-config.yaml

``` yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 30007
    hostPort: 9000
```

Create cluster:

    kind create cluster --name day2-cluster --config kind-config.yaml

Load Docker image into kind:

    kind load docker-image python-ui:latest --name day2-cluster

------------------------------------------------------------------------

## Kubernetes Deployment

Deploy app:

    kubectl apply -f k8s/

Verify:

    kubectl get pods
    kubectl get svc

------------------------------------------------------------------------

## Access the App

Open browser:

    http://<EC2-PUBLIC-IP>:9000

or from EC2:

    curl localhost:9000

------------------------------------------------------------------------

## Troubleshooting Guide

### Issue 1: curl localhost:8501 failed

Error:

    curl: (7) Failed to connect to localhost port 8501

Cause:

The app was exposed via NodePort 30007, not 8501. 8501 is the internal
container port.

Fix:

    kubectl port-forward service/python-ui-service 9000:80

------------------------------------------------------------------------

### Issue 2: port-forward failed --- address already in use

Error:

    bind: address already in use

Cause:

Port 8501 was already occupied on the EC2 host.

Fix:

    kubectl port-forward service/python-ui-service 9000:80

Optional check:

    sudo lsof -i :8501

------------------------------------------------------------------------

### Issue 3: NodePort not reachable externally

Cause:

kind runs inside Docker. NodePort is not automatically exposed to host
network.

Fix:

Recreate cluster with port mapping:

    extraPortMappings:
      - containerPort: 30007
        hostPort: 9000

------------------------------------------------------------------------

### Issue 4: Verify internal connectivity

    kubectl run curl --rm -it --image=curlimages/curl -- sh
    curl python-ui-service

If HTML returns → service is healthy.

------------------------------------------------------------------------

## Debug Commands

    kubectl get pods -o wide
    kubectl logs deployment/python-ui
    kubectl describe pod <pod-name>
    kubectl port-forward service/python-ui-service 9000:80

Delete deployment:

    kubectl delete -f k8s/

Delete cluster:

    kind delete cluster --name day2-cluster

------------------------------------------------------------------------

## Key Learnings

-   NodePort ≠ automatically exposed in kind
-   port-forward binds to host OS ports
-   port conflicts happen at OS level, not Kubernetes
-   extraPortMappings is required for external access
-   always verify internal service connectivity first

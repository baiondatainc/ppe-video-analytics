# 🚀 Deployment Guide

## Deployment Targets

This application can be deployed to:

1. **Local Development**: Laptop/Desktop
2. **Google Cloud Run**: Serverless containers
3. **Google Kubernetes Engine (GKE)**: Kubernetes clusters
4. **Cloud Run with Cloud Load Balancing**: Production setup

## Prerequisites

- Google Cloud Project with billing enabled
- `gcloud` CLI installed and authenticated
- Docker (for containerization)
- Vertex AI API enabled in GCP

## Deployment Steps

### 1. Enable Required APIs

```bash
gcloud services enable \
  artifactregistry.googleapis.com \
  cloudbuild.googleapis.com \
  run.googleapis.com \
  aiplatform.googleapis.com
```

### 2. Backend Deployment (Cloud Run)

#### Build and Push Docker Image

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install FFmpeg
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Deploy to Cloud Run

```bash
cd backend

# Build and deploy
gcloud run deploy ppe-detection-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT_ID=$PROJECT_ID,VERTEX_ENDPOINT_ID=$ENDPOINT_ID \
  --memory 2Gi \
  --cpu 2 \
  --timeout 3600

# Get the service URL
gcloud run services describe ppe-detection-api --region us-central1 --format='value(status.url)'
```

### 3. Frontend Deployment (Cloud Run)

#### Build the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Build for production
npm run build

# Output: dist/ directory
```

#### Create Frontend Dockerfile

Create `frontend/Dockerfile`:

```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine

COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

#### Create nginx.conf

```nginx
events {
    worker_connections 1024;
}

http {
    server {
        listen 80;
        root /usr/share/nginx/html;
        index index.html;

        # Enable SPA routing
        location / {
            try_files $uri $uri/ /index.html;
        }

        # Proxy API calls to backend
        location /api {
            proxy_pass http://backend-service:8000;
        }

        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
}
```

#### Deploy Frontend to Cloud Run

```bash
cd frontend

gcloud run deploy ppe-detection-ui \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 512Mi \
  --cpu 1

# Get the service URL
gcloud run services describe ppe-detection-ui --region us-central1 --format='value(status.url)'
```

### 4. Configure CORS

Update backend main.py if deploying frontend and backend separately:

```python
from fastapi.middleware.cors import CORSMiddleware

# In startup:
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],  # Use actual frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 5. Vertex AI Endpoint Setup

1. Go to Vertex AI → Endpoints in GCP Console
2. Create a new endpoint with your model
3. Note the endpoint ID
4. Set `VERTEX_ENDPOINT_ID` in backend environment variables

## GKE Deployment (Production)

### Create GKE Cluster

```bash
gcloud container clusters create ppe-detection \
  --region us-central1 \
  --num-nodes 3 \
  --machine-type n1-standard-2 \
  --enable-autoscaling \
  --min-nodes 1 \
  --max-nodes 5
```

### Create Container Artifacts

```bash
# Create Artifact Registry
gcloud artifacts repositories create video-analytics \
  --repository-format=docker \
  --location=us-central1

# Build and push images
docker build -t us-central1-docker.pkg.dev/$PROJECT_ID/video-analytics/api:1.0 backend/
docker build -t us-central1-docker.pkg.dev/$PROJECT_ID/video-analytics/ui:1.0 frontend/

docker push us-central1-docker.pkg.dev/$PROJECT_ID/video-analytics/api:1.0
docker push us-central1-docker.pkg.dev/$PROJECT_ID/video-analytics/ui:1.0
```

### Create Kubernetes Manifests

Create `k8s/backend-deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: ppe-detection-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: ppe-detection-api
  template:
    metadata:
      labels:
        app: ppe-detection-api
    spec:
      containers:
      - name: api
        image: us-central1-docker.pkg.dev/PROJECT_ID/video-analytics/api:1.0
        ports:
        - containerPort: 8000
        env:
        - name: GCP_PROJECT_ID
          value: "PROJECT_ID"
        resources:
          requests:
            cpu: 500m
            memory: 1Gi
          limits:
            cpu: 2000m
            memory: 2Gi
---
apiVersion: v1
kind: Service
metadata:
  name: ppe-detection-api
spec:
  type: LoadBalancer
  selector:
    app: ppe-detection-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
```

### Deploy to GKE

```bash
gcloud container clusters get-credentials ppe-detection --region us-central1

kubectl apply -f k8s/

# Monitor
kubectl get pods
kubectl get services
```

## Monitoring and Logging

### Cloud Logging

```bash
# View logs
gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=ppe-detection-api" --limit 50 --format json

# Create log sink
gcloud logging sinks create api-sink logging.googleapis.com/projects/$PROJECT_ID/logs/ppe-api \
  --log-filter="resource.type=cloud_run_revision"
```

### Cloud Monitoring

1. Go to Cloud Monitoring in GCP Console
2. Create dashboard for:
   - Request rate
   - Error rate
   - Latency percentiles
   - Pod memory/CPU usage

## Auto-Scaling Configuration

### Cloud Run Auto-Scaling

```bash
gcloud run services update ppe-detection-api \
  --region us-central1 \
  --max-instances 100 \
  --concurrency 50
```

### GKE Horizontal Pod Autoscaling

```bash
kubectl autoscale deployment ppe-detection-api \
  --min=2 --max=10 \
  --cpu-percent=70
```

## Environment Configuration

### Production Environment Variables

**Backend (.env)**
```
GCP_PROJECT_ID=production-project-id
GCP_REGION=us-central1
VERTEX_ENDPOINT_ID=production-endpoint-id
PORT=8000
BATCH_SIZE=16
CONFIDENCE_THRESHOLD=0.6
LOG_LEVEL=WARNING
DEBUG=False
```

**Frontend (.env.production)**
```
VITE_API_URL=https://api.ppe-detection.example.com
```

## Health Checks

### Backend Health Endpoint

```bash
curl -X GET https://ppe-detection-api.example.com/health
```

### WebSocket Health Check

Create a simple health monitoring script:

```python
import asyncio
import websockets

async def check_websocket():
    uri = "wss://ppe-detection-api.example.com/streams/ws/test-stream-id"
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket healthy")
    except Exception as e:
        print(f"❌ WebSocket error: {e}")

asyncio.run(check_websocket())
```

## Rollback Procedure

### Cloud Run Rollback

```bash
# List revisions
gcloud run revisions list --service ppe-detection-api --region us-central1

# Route traffic to previous version
gcloud run services update-traffic ppe-detection-api \
  --to-revisions REVISION_NAME=100 \
  --region us-central1
```

### GKE Rollback

```bash
# View rollout history
kubectl rollout history deployment/ppe-detection-api

# Rollback to previous version
kubectl rollout undo deployment/ppe-detection-api
```

## Performance Optimization

1. **Vertex AI**: Use GPU endpoints for inference
2. **Caching**: Implement Redis for state management
3. **Load Balancing**: Use Cloud Load Balancing
4. **CDN**: Use Cloud CDN for frontend assets
5. **Database**: Consider Cloud Firestore for persistent state

## Security Best Practices

1. **Service Accounts**: Use specific service accounts per component
2. **Network**: Use VPC and Cloud NAT
3. **Secrets**: Store sensitive data in Secret Manager
4. **HTTPS**: Enforce HTTPS with Cloud Load Balancing
5. **Authentication**: Add IAM authentication for APIs

---

For more details, refer to [Google Cloud Documentation](https://cloud.google.com/docs)

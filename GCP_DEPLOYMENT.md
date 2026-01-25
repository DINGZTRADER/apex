# Deploying APEX to Google Cloud Run

Deploying a multi-container stack (Frontend + Backend + Database) to Cloud Run requires a few more steps than local development because Cloud Run is for stateless containers. You must use a managed database (Cloud SQL) for persistence.

## Prerequisites

1. [Google Cloud SDK (gcloud)](https://cloud.google.com/sdk/docs/install) installed and authenticated.
2. A Google Cloud Project with billing enabled.

## Step 1: Initial Setup

Login to Google Cloud:

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

Enable necessary APIs:

```bash
gcloud services enable run.googleapis.com sqladmin.googleapis.com artifactregistry.googleapis.com redis.googleapis.com
```

## Step 2: Create a Cloud SQL Instance (PostgreSQL)

Cloud Run services need a persistent place to store data.

```bash
# Create the instance (this takes a few minutes)
gcloud sql instances create apex-db-instance \
    --database-version=POSTGRES_15 \
    --cpu=1 \
    --memory=3840MiB \
    --region=us-central1

# Create the database
gcloud sql databases create apex --instance=apex-db-instance

# Set the password for the 'postgres' user
gcloud sql users set-password postgres \
    --instance=apex-db-instance \
    --password=YOUR_SECURE_PASSWORD
```

## Step 3: Create Artifact Respository

To store your Docker images:

```bash
gcloud artifacts repositories create apex-repo \
    --repository-format=docker \
    --location=us-central1
```

## Step 4: Build and Push Images

### Backend

```bash
# Build
docker build -t us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-backend:latest ./backend

# Push
docker push us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-backend:latest
```

### Frontend

```bash
# Build (NOTE: You must set the VITE_API_URL to your production backend URL first. 
# Since we don't have it yet, you might need to deploy backend first, get the URL, rebuild frontend, and deploy frontend.)
docker build -t us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-frontend:latest ./frontend

# Push
docker push us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-frontend:latest
```

## Step 5: Deploy Backend Service

```bash
gcloud run deploy apex-backend \
    --image us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-backend:latest \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars="DATABASE_URL=postgresql://postgres:YOUR_SECURE_PASSWORD@/apex?host=/cloudsql/YOUR_PROJECT_ID:us-central1:apex-db-instance" \
    --set-env-vars="SECRET_KEY=super-secret-key" \
    --set-cloudsql-instances=YOUR_PROJECT_ID:us-central1:apex-db-instance
```

**Note the URL returned.** This is your `BACKEND_URL`.

## Step 6: Deploy Frontend Service

1. Update your frontend build with the Backend URL:
   - In `frontend/.env`, set `VITE_API_URL=https://YOUR-BACKEND-URL`
   - Rebuild the frontend image (Step 4).
   - Push the frontend image.

2. Deploy:

```bash
gcloud run deploy apex-frontend \
    --image us-central1-docker.pkg.dev/YOUR_PROJECT_ID/apex-repo/apex-frontend:latest \
    --region us-central1 \
    --allow-unauthenticated
```

## Step 7: Database Migration

Run migration from your local machine (connecting via proxy) or create a "job" in Cloud Run to run `alembic upgrade head`.

## Alternative: Compute Engine (Simpler)

If you just want to "lift and shift" your local docker-compose setup without configuring Cloud SQL:

1. Create a Compute Engine VM (e.g., e2-medium).
2. SSH into the VM.
3. Install Docker & Docker Compose.
4. git clone your repo.
5. Run `docker-compose up -d --build`.
6. Open the VM's External IP (ensure firewall allows port 80/443).

#!/bin/bash
set -e

# Configuration
PROJECT_ID=$(gcloud config get-value project)
REGION="us-central1"
DB_INSTANCE_NAME="apex-db"
DB_NAME="apex"
REPO_NAME="apex-repo"
BACKEND_SERVICE="apex-backend"
FRONTEND_SERVICE="apex-frontend"

echo "🚀 Starting Deployment to Google Cloud Project: $PROJECT_ID"

# Check for gcloud CLI
if ! command -v gcloud &> /dev/null; then
    echo "❌ Error: 'gcloud' command not found."
    echo "💡 Recommendation: Run this script in Google Cloud Shell (https://shell.cloud.google.com) where gcloud is pre-installed."
    echo "   Or install the Google Cloud SDK locally: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

# 1. Enable APIs
echo "📦 Enabling necessary APIs..."
gcloud services enable run.googleapis.com sqladmin.googleapis.com artifactregistry.googleapis.com redis.googleapis.com compute.googleapis.com

# 2. Create Artifact Registry
if ! gcloud artifacts repositories describe $REPO_NAME --location=$REGION > /dev/null 2>&1; then
    echo "📦 Creating Artifact Registry..."
    gcloud artifacts repositories create $REPO_NAME --repository-format=docker --location=$REGION
else
    echo "✅ Artifact Registry exists."
fi

# 3. Create Cloud SQL Instance (Postgres)
if ! gcloud sql instances describe $DB_INSTANCE_NAME > /dev/null 2>&1; then
    echo "🗄️ Creating Cloud SQL Instance (this may take a few minutes)..."
    gcloud sql instances create $DB_INSTANCE_NAME --database-version=POSTGRES_15 --cpu=1 --memory=4096MiB --region=$REGION --root-password="postgres123"
    gcloud sql databases create $DB_NAME --instance=$DB_INSTANCE_NAME
else
    echo "✅ Cloud SQL Instance exists."
fi

# Get Connection Name
DB_CONNECTION_NAME=$(gcloud sql instances describe $DB_INSTANCE_NAME --format="value(connectionName)")
echo "ℹ️ DB Connection Name: $DB_CONNECTION_NAME"

# 4. Build and Deploy Backend
echo "🔨 Building Backend..."
gcloud builds submit ./backend --tag $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$BACKEND_SERVICE:latest

echo "🚀 Deploying Backend..."
gcloud run deploy $BACKEND_SERVICE \
    --image $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$BACKEND_SERVICE:latest \
    --region $REGION \
    --allow-unauthenticated \
    --add-cloudsql-instances $DB_CONNECTION_NAME \
    --set-env-vars "DATABASE_URL=postgresql://postgres:postgres123@localhost/apex?host=/cloudsql/$DB_CONNECTION_NAME" \
    --set-env-vars "SECRET_KEY=$(openssl rand -base64 32)" \
    --set-env-vars "DEBUG=False"

# Get Backend URL
BACKEND_URL=$(gcloud run services describe $BACKEND_SERVICE --region $REGION --format 'value(status.url)')
echo "✅ Backend deployed at: $BACKEND_URL"

# 5. Build and Deploy Frontend
echo "🔨 Building Frontend (injecting Backend URL)..."
# We need to write a temporary .env for the build
echo "VITE_API_URL=$BACKEND_URL" > ./frontend/.env.production

gcloud builds submit ./frontend --tag $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$FRONTEND_SERVICE:latest

echo "🚀 Deploying Frontend..."
gcloud run deploy $FRONTEND_SERVICE \
    --image $REGION-docker.pkg.dev/$PROJECT_ID/$REPO_NAME/$FRONTEND_SERVICE:latest \
    --region $REGION \
    --allow-unauthenticated

# Get Frontend URL
FRONTEND_URL=$(gcloud run services describe $FRONTEND_SERVICE --region $REGION --format 'value(status.url)')

echo "🎉 Deployment Complete!"
echo "------------------------------------------------"
echo "Frontend: $FRONTEND_URL"
echo "Backend:  $BACKEND_URL"
echo "------------------------------------------------"

#!/bin/bash
# APEX Deployment Script
# Usage: ./deploy.sh [environment]

set -e

ENVIRONMENT=${1:-production}
COMPOSE_FILE="docker-compose.yml"

echo "============================================"
echo "APEX Deployment - $ENVIRONMENT"
echo "============================================"

# Validate environment
if [[ "$ENVIRONMENT" != "production" && "$ENVIRONMENT" != "staging" ]]; then
    echo "Error: Invalid environment. Use 'production' or 'staging'"
    exit 1
fi

# Check for required files
if [ ! -f ".env" ]; then
    echo "Error: .env file not found. Copy .env.example and configure."
    exit 1
fi

# Pull latest code (if git repo)
if [ -d ".git" ]; then
    echo "Pulling latest changes..."
    git pull origin main
fi

# Build images
echo "Building Docker images..."
docker-compose -f $COMPOSE_FILE build --no-cache

# Database migrations
echo "Running database migrations..."
docker-compose -f $COMPOSE_FILE run --rm backend alembic upgrade head

# Stop existing containers
echo "Stopping existing containers..."
docker-compose -f $COMPOSE_FILE down

# Start new containers
echo "Starting containers..."
if [ "$ENVIRONMENT" == "production" ]; then
    docker-compose -f $COMPOSE_FILE --profile production up -d
else
    docker-compose -f $COMPOSE_FILE up -d
fi

# Wait for services
echo "Waiting for services to start..."
sleep 10

# Health check
echo "Running health checks..."
BACKEND_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)
if [ "$BACKEND_HEALTH" == "200" ]; then
    echo "✓ Backend is healthy"
else
    echo "✗ Backend health check failed (HTTP $BACKEND_HEALTH)"
fi

FRONTEND_HEALTH=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
if [ "$FRONTEND_HEALTH" == "200" ]; then
    echo "✓ Frontend is healthy"
else
    echo "✗ Frontend health check failed (HTTP $FRONTEND_HEALTH)"
fi

echo ""
echo "============================================"
echo "Deployment complete!"
echo "============================================"
echo ""
echo "Services:"
echo "  - Frontend:  http://localhost:3000"
echo "  - Backend:   http://localhost:8000"
echo "  - API Docs:  http://localhost:8000/docs"
echo "  - Odoo:      http://localhost:8069"
echo ""

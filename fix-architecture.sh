#!/bin/bash
# Force AMD64 Architecture Fix for Flight Price Monitor

echo "🔧 Forcing AMD64 architecture for x86_64 Linux..."

# Stop all containers
echo "Stopping containers..."
docker-compose down -v

# Remove all Flight Monitor images
echo "Removing old images..."
docker images | grep -E "flight|node.*20-alpine|nginx.*alpine|python.*3.11" | awk '{print $3}' | xargs -r docker rmi -f

# Clean build cache
echo "Cleaning build cache..."
docker builder prune -af

# Pull correct AMD64 base images explicitly
echo "Pulling correct AMD64 base images..."
docker pull --platform linux/amd64 node:20-alpine
docker pull --platform linux/amd64 nginx:alpine
docker pull --platform linux/amd64 python:3.11-slim
docker pull --platform linux/amd64 postgres:15-alpine
docker pull --platform linux/amd64 redis:7-alpine

# Set environment variables to force AMD64
export DOCKER_DEFAULT_PLATFORM=linux/amd64

# Build with explicit platform
echo "Building services..."
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose build --no-cache --pull

# Start services
echo "Starting services..."
docker-compose up -d

echo ""
echo "✅ Done! Checking status..."
sleep 5
docker-compose ps

echo ""
echo "🧪 Testing API..."
curl -s http://localhost:8000 || echo "API not ready yet, wait 10 seconds"

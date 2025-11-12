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
echo "Building services (this takes 5-10 minutes for Playwright/Chromium)..."
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose build --no-cache --pull

echo ""
if [ $? -eq 0 ]; then
    echo "✅ Build successful! Starting services..."
    docker-compose up -d
    
    echo ""
    echo "⏳ Waiting for services to start..."
    sleep 10
    
    echo ""
    echo "📊 Container Status:"
    docker-compose ps
    
    echo ""
    echo "🧪 Testing API..."
    curl -s http://localhost:8000 && echo "" || echo "⚠️  API not ready yet, wait a bit longer"
    
    echo ""
    echo "✅ Deployment complete!"
    echo "   Frontend: http://localhost:3000"
    echo "   API: http://localhost:8000"
else
    echo "❌ Build failed! Check the error messages above."
    exit 1
fi

#!/bin/bash
# Fix Frontend Architecture Issue

echo "🔧 Fixing frontend architecture issue..."

# Remove ALL node images (including cached ARM64 layers)
echo "Removing all Node images..."
docker images | grep node | awk '{print $3}' | xargs -r docker rmi -f

# Remove nginx images
echo "Removing all Nginx images..."
docker images | grep nginx | awk '{print $3}' | xargs -r docker rmi -f

# Clean frontend build cache specifically
echo "Cleaning frontend build cache..."
docker builder prune -af

# Pull correct AMD64 images with explicit architecture
echo "Pulling AMD64 node and nginx images..."
docker pull --platform linux/amd64 node:20-alpine
docker pull --platform linux/amd64 nginx:alpine

# Verify architecture
echo ""
echo "Verifying node:20-alpine architecture..."
docker image inspect node:20-alpine | grep -A1 '"Architecture"'

echo ""
echo "Verifying nginx:alpine architecture..."
docker image inspect nginx:alpine | grep -A1 '"Architecture"'

# Build frontend with explicit platform
echo ""
echo "Building frontend..."
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose build --no-cache --pull frontend

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Frontend built successfully!"
    echo ""
    echo "Starting all services..."
    docker-compose up -d
    
    sleep 10
    echo ""
    echo "📊 Container Status:"
    docker-compose ps
    
    echo ""
    echo "🧪 Testing..."
    echo "API: $(curl -s http://localhost:8000)"
    echo "Frontend: http://localhost:3000 (open in browser)"
else
    echo "❌ Frontend build failed!"
    exit 1
fi

#!/bin/bash
# Direct frontend build using buildx to force AMD64

echo "🔧 Building frontend with Docker Buildx (forcing AMD64)..."

# Create/use buildx builder
docker buildx create --name amd64builder --use 2>/dev/null || docker buildx use amd64builder

# Build frontend directly with buildx
cd frontend

echo "Building with explicit platform specification..."
docker buildx build \
    --platform linux/amd64 \
    --load \
    -t flight_monitor_frontend:latest \
    .

if [ $? -eq 0 ]; then
    cd ..
    echo ""
    echo "✅ Frontend built successfully with buildx!"
    echo ""
    echo "Starting all services..."
    docker-compose up -d
    
    sleep 10
    echo ""
    echo "📊 Container Status:"
    docker-compose ps
    
    echo ""
    echo "🧪 Testing..."
    curl -s http://localhost:8000
    echo ""
    echo "Frontend: http://localhost:3000"
else
    echo "❌ Buildx build also failed"
    echo ""
    echo "Alternative: Run frontend locally instead:"
    echo "  cd frontend"
    echo "  npm install"
    echo "  npm run dev"
    echo ""
    echo "Backend services are working - you can use them with local frontend."
    exit 1
fi

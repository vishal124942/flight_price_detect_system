#!/bin/bash

echo "🚀 Rebuilding Frontend with Beautiful Design..."
echo ""

# Stop containers
echo "Step 1: Stopping containers..."
docker-compose stop frontend

# Remove old frontend container and image
echo "Step 2: Removing old frontend container and image..."
docker-compose rm -f frontend
docker rmi flight-price-monitor-frontend 2>/dev/null || true

# Rebuild frontend without cache
echo "Step 3: Building fresh frontend image (this may take 2-3 minutes)..."
docker-compose build --no-cache frontend

# Start the frontend
echo "Step 4: Starting frontend..."
docker-compose up -d frontend

echo ""
echo "✅ Frontend rebuilt successfully!"
echo ""
echo "🎨 Now open http://localhost:3000 in your browser"
echo "   IMPORTANT: Do a hard refresh (Ctrl+Shift+R on Windows/Linux or Cmd+Shift+R on Mac)"
echo ""
echo "You should now see:"
echo "  ✨ Purple/indigo gradient backgrounds"
echo "  ✨ Beautiful animated cards"
echo "  ✨ Modern glassmorphism effects"
echo "  ✨ Smooth hover animations"
echo ""

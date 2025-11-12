#!/bin/bash
# Universal deployment script for Linux x86_64 and Mac ARM64
# Auto-detects platform and deploys accordingly

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Flight Price Monitor - Universal Deployment${NC}"
echo ""

# Detect platform
OS=$(uname -s)
ARCH=$(uname -m)

echo "Detected system: $OS $ARCH"

# Set platform based on architecture
if [[ "$ARCH" == "arm64" ]] || [[ "$ARCH" == "aarch64" ]]; then
    export DOCKER_PLATFORM="linux/arm64"
    PLATFORM_NAME="ARM64 (Mac M1/M2/M3 or ARM Linux)"
elif [[ "$ARCH" == "x86_64" ]] || [[ "$ARCH" == "amd64" ]]; then
    export DOCKER_PLATFORM="linux/amd64"
    PLATFORM_NAME="x86_64 (Intel/AMD)"
else
    echo -e "${YELLOW}⚠️  Unknown architecture: $ARCH${NC}"
    echo "Defaulting to linux/amd64"
    export DOCKER_PLATFORM="linux/amd64"
    PLATFORM_NAME="x86_64 (Intel/AMD) - default"
fi

echo -e "${GREEN}✓ Platform: $PLATFORM_NAME${NC}"
echo ""

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo ""
    echo "Please create .env file with your configuration."
    echo "See .env.example for reference or use the create-env.sh script."
    echo ""
    exit 1
fi

echo -e "${GREEN}✓ .env file found${NC}"

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Docker is not running${NC}"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Ask for deployment type
echo -e "${YELLOW}Select deployment type:${NC}"
echo "1) Fresh deployment (clean build, may take 5-10 minutes)"
echo "2) Quick restart (use existing images)"
echo "3) Rebuild only (don't start services)"
echo ""
read -p "Enter choice [1-3]: " choice

case $choice in
    1)
        echo -e "${BLUE}🧹 Cleaning previous deployment...${NC}"
        docker-compose down -v 2>/dev/null || true
        
        echo -e "${BLUE}🗑️  Removing old images...${NC}"
        docker images | grep flight | awk '{print $3}' | xargs -r docker rmi -f 2>/dev/null || true
        
        echo -e "${BLUE}🔨 Building services for $PLATFORM_NAME...${NC}"
        DOCKER_DEFAULT_PLATFORM=$DOCKER_PLATFORM docker-compose build --no-cache --pull
        
        echo -e "${BLUE}🚀 Starting services...${NC}"
        docker-compose up -d
        ;;
    2)
        echo -e "${BLUE}🔄 Restarting services...${NC}"
        docker-compose restart
        ;;
    3)
        echo -e "${BLUE}🔨 Building services for $PLATFORM_NAME...${NC}"
        DOCKER_DEFAULT_PLATFORM=$DOCKER_PLATFORM docker-compose build --no-cache --pull
        echo -e "${GREEN}✅ Build complete (services not started)${NC}"
        exit 0
        ;;
    *)
        echo -e "${RED}Invalid choice${NC}"
        exit 1
        ;;
esac

# Wait for services
echo ""
echo -e "${BLUE}⏳ Waiting for services to start...${NC}"
sleep 15

# Check status
echo ""
echo -e "${BLUE}📊 Container Status:${NC}"
docker-compose ps

# Test API
echo ""
echo -e "${BLUE}🧪 Testing API...${NC}"
if curl -s http://localhost:8000 > /dev/null 2>&1; then
    API_RESPONSE=$(curl -s http://localhost:8000)
    echo -e "${GREEN}✓ API is running: $API_RESPONSE${NC}"
else
    echo -e "${YELLOW}⚠️  API not responding yet (may need more time)${NC}"
fi

# Success message
echo ""
echo -e "${GREEN}✅ Deployment complete!${NC}"
echo ""
echo -e "${BLUE}Access your application:${NC}"
echo "  Frontend: http://localhost:3000"
echo "  API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo -e "${BLUE}Useful commands:${NC}"
echo "  View logs: docker-compose logs -f"
echo "  Stop: docker-compose down"
echo "  Restart: docker-compose restart"
echo ""
echo -e "${BLUE}Platform: $PLATFORM_NAME${NC}"
echo ""

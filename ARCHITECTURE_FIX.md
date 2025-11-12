# Definitive Architecture Fix

## The Problem

Docker is using cached ARM64 images even though `platform: linux/amd64` is specified in `docker-compose.yml`. The specific error:

```
exec /bin/sh: exec format error
```

This happens because Docker cached ARM64 versions of `node:20-alpine` and other base images.

## The Solution

Run the automated fix script that forces AMD64:

```bash
bash fix-architecture.sh
```

## Manual Fix (If Script Doesn't Work)

### Step 1: Complete Clean

```bash
# Stop everything
docker-compose down -v

# Remove ALL images (this is important)
docker images | grep -E "flight|node|nginx|python|postgres|redis" | awk '{print $3}' | xargs docker rmi -f

# Clean everything
docker system prune -af --volumes
docker builder prune -af
```

### Step 2: Pull Correct Base Images

```bash
# Explicitly pull AMD64 versions
docker pull --platform linux/amd64 node:20-alpine
docker pull --platform linux/amd64 nginx:alpine
docker pull --platform linux/amd64 python:3.11-slim
docker pull --platform linux/amd64 postgres:15-alpine
docker pull --platform linux/amd64 redis:7-alpine
```

### Step 3: Build With Platform Override

```bash
# Set environment variable
export DOCKER_DEFAULT_PLATFORM=linux/amd64

# Build with platform set
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose build --no-cache --pull

# Start
docker-compose up -d
```

## Verify Architecture

After building, verify the images are AMD64:

```bash
# Check image architecture
docker image inspect node:20-alpine | grep Architecture
# Should show: "Architecture": "amd64"

docker image inspect nginx:alpine | grep Architecture
# Should show: "Architecture": "amd64"
```

## Alternative: Use Buildx

If the above doesn't work, use Docker Buildx:

```bash
# Create builder
docker buildx create --name amd64builder --use

# Build for AMD64 explicitly
docker buildx build --platform linux/amd64 --load -t flight_monitor_api .
docker buildx build --platform linux/amd64 --load -t flight_monitor_frontend ./frontend

# Tag for docker-compose
docker tag flight_monitor_api flightpricewatch-api
docker tag flight_monitor_frontend flightpricewatch-frontend

# Start with pre-built images
docker-compose up -d
```

## Check Your Docker Setup

Verify Docker is configured correctly for your system:

```bash
# Check system architecture
uname -m
# Must show: x86_64

# Check Docker architecture
docker info | grep Architecture
# Must show: Architecture: x86_64

# Check Docker version
docker --version
# Should be 20.10+ or newer
```

## Nuclear Option: Reset Docker

If nothing works, reset Docker completely:

```bash
# Ubuntu/Debian
sudo systemctl stop docker
sudo rm -rf /var/lib/docker
sudo systemctl start docker

# Then re-pull images
docker pull --platform linux/amd64 node:20-alpine
docker pull --platform linux/amd64 nginx:alpine
docker pull --platform linux/amd64 python:3.11-slim

# Then build
export DOCKER_DEFAULT_PLATFORM=linux/amd64
docker-compose build --no-cache
docker-compose up -d
```

## Success Indicators

You'll know it worked when:

1. ✅ No "exec format error" during build
2. ✅ All containers show "Up" status
3. ✅ `docker image inspect node:20-alpine | grep Architecture` shows "amd64"
4. ✅ API responds at http://localhost:8000
5. ✅ Frontend loads at http://localhost:3000

## Why This Happens

Docker caches image layers by digest, not by architecture. When you previously pulled ARM64 images, Docker cached them. Even with `platform: linux/amd64` in docker-compose.yml, Docker may use the cached ARM64 layers if they match the digest.

The solution is to:
1. Remove ALL cached images
2. Explicitly pull AMD64 versions
3. Set `DOCKER_DEFAULT_PLATFORM=linux/amd64`
4. Build with `--no-cache --pull`

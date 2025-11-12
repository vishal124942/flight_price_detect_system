# Final Fix - Frontend Architecture Issue

## Status

✅ **Backend services built successfully** (API, Worker, Beat)  
❌ **Frontend still failing** - Cached ARM64 node:20-alpine image

## The Problem

Docker cached an ARM64 version of `node:20-alpine` in a layer that's not being cleared by the normal cleanup. Even though we pulled AMD64 versions, Docker is using the cached ARM64 layer during the build.

## The Solution

Run this script to **forcefully remove all Node and Nginx images** and rebuild:

```bash
bash fix-frontend.sh
```

This script will:
1. Remove ALL node images (clears ARM64 cache)
2. Remove ALL nginx images
3. Clean build cache
4. Pull AMD64 versions explicitly
5. Verify architecture is correct
6. Build frontend
7. Start all services

## Alternative: Manual Steps

If the script doesn't work, run these commands manually:

### Step 1: Nuclear Clean of Frontend Images

```bash
# Stop everything
docker-compose down

# Remove ALL node images
docker images | grep node | awk '{print $3}' | xargs docker rmi -f

# Remove ALL nginx images  
docker images | grep nginx | awk '{print $3}' | xargs docker rmi -f

# Clean build cache
docker builder prune -af
```

### Step 2: Pull Correct Images

```bash
# Pull AMD64 explicitly
docker pull --platform linux/amd64 node:20-alpine
docker pull --platform linux/amd64 nginx:alpine

# Verify they're AMD64
docker image inspect node:20-alpine | grep Architecture
# Should show: "Architecture": "amd64"

docker image inspect nginx:alpine | grep Architecture
# Should show: "Architecture": "amd64"
```

### Step 3: Build Frontend

```bash
# Set platform environment variable
export DOCKER_DEFAULT_PLATFORM=linux/amd64

# Build ONLY frontend
DOCKER_DEFAULT_PLATFORM=linux/amd64 docker-compose build --no-cache --pull frontend

# Start all services (backend is already built)
docker-compose up -d
```

## Verification

After successful build:

```bash
# Check all containers
docker-compose ps

# All should show "Up":
# flight_monitor_api         Up
# flight_monitor_beat        Up  
# flight_monitor_db          Up
# flight_monitor_frontend    Up
# flight_monitor_redis       Up
# flight_monitor_worker      Up

# Test API
curl http://localhost:8000
# Returns: {"message":"Flight Price Monitor API"}

# Open frontend
# http://localhost:3000
```

## Why This Happens

Docker's layer caching is very aggressive. Even when you specify `platform: linux/amd64` in docker-compose.yml, if Docker finds a cached layer with the same digest (even if it's ARM64), it may reuse it.

The solution is to:
1. **Remove ALL images** of that base (not just tagged ones)
2. **Pull explicitly** with `--platform` flag
3. **Verify** the architecture before building
4. **Build with environment variable** set

## Success Indicators

✅ No "exec format error" during frontend build  
✅ All 6 containers running  
✅ API responds at port 8000  
✅ Frontend loads at port 3000  

---

**Run `bash fix-frontend.sh` now to complete the deployment!**

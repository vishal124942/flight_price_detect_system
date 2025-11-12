# Docker Architecture Fix

## Problem

The Docker build was failing with:
```
exec /bin/sh: exec format error
```

This error occurs when there's a **CPU architecture mismatch** between the Docker images and the host system.

## Root Cause

The `docker-compose.yml` was configured for **ARM64** architecture (Apple Silicon, ARM servers), but your Linux system uses **x86_64 (AMD64)** architecture.

## Solution

Updated all `platform` specifications in `docker-compose.yml` from `linux/arm64` to `linux/amd64`.

### Changes Made

**docker-compose.yml:**
```yaml
# Before (ARM64)
services:
  postgres:
    platform: linux/arm64  # ❌ Wrong for x86_64 systems
  
# After (AMD64)
services:
  postgres:
    platform: linux/amd64  # ✅ Correct for x86_64 systems
```

**frontend/Dockerfile:**
```dockerfile
# Correct approach - NO platform in Dockerfile
# Platform is specified in docker-compose.yml instead
FROM node:20-alpine AS builder
FROM nginx:alpine

# ✅ This is the Docker-recommended approach
# docker-compose.yml handles platform specification:
#   frontend:
#     platform: linux/amd64
```

**Why this matters:**
Docker warns against hardcoding `--platform` in Dockerfiles because:
- It reduces flexibility
- Makes images architecture-specific
- Prevents multi-platform builds
- docker-compose.yml is the proper place for platform specification

## How to Deploy Now

### 1. Clean Previous Build Attempts

```bash
# Stop and remove all containers
docker-compose down -v

# Remove old images
docker rmi $(docker images -q flight*)

# Clean build cache
docker system prune -af
```

### 2. Build and Run

```bash
# Build with no cache (ensures fresh build)
docker-compose build --no-cache

# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### 3. Verify Services

```bash
# Check API
curl http://localhost:8000
# Should return: {"message":"Flight Price Monitor API"}

# Check frontend
curl http://localhost:3000
# Should return HTML

# View logs
docker-compose logs -f api
docker-compose logs -f celery_worker
```

## Architecture Detection

To check your system architecture:

```bash
# Linux/Mac
uname -m

# Outputs:
# x86_64   → Use linux/amd64
# aarch64  → Use linux/arm64
# armv7l   → Use linux/arm/v7
```

## Multi-Architecture Support (Optional)

If you need the system to work on **both AMD64 and ARM64**, you can:

### Option 1: Auto-detect (Remove Platform Specification)

Remove all `platform:` lines from `docker-compose.yml`:

```yaml
services:
  postgres:
    image: postgres:15-alpine
    # No platform specification - Docker auto-detects
```

### Option 2: Build Multi-Arch Images

Use Docker buildx:

```bash
# Create multi-arch builder
docker buildx create --name multiarch --use

# Build for both architectures
docker buildx build --platform linux/amd64,linux/arm64 -t flightmonitor:latest .

# Or in docker-compose
docker buildx bake -f docker-compose.yml
```

## Current Configuration

Your system is now configured for:
- ✅ **x86_64 (AMD64)** - Intel/AMD processors
- ✅ Works on: Ubuntu, Debian, CentOS, Fedora, most cloud servers
- ✅ Compatible with: AWS EC2 (t2/t3), DigitalOcean, Linode, Hetzner

## Quick Reference

| System Type | Architecture | Platform Setting |
|-------------|--------------|------------------|
| Intel/AMD Desktop | x86_64 | `linux/amd64` |
| Intel/AMD Server | x86_64 | `linux/amd64` |
| Apple Silicon (M1/M2) | aarch64 | `linux/arm64` |
| ARM Server | aarch64 | `linux/arm64` |
| Raspberry Pi 4 | aarch64 | `linux/arm64` |

## Troubleshooting

### Still Getting "exec format error"?

```bash
# 1. Verify your architecture
uname -m

# 2. Clean everything
docker-compose down -v
docker system prune -af

# 3. Update Docker
sudo apt-get update
sudo apt-get install --only-upgrade docker-ce docker-ce-cli

# 4. Rebuild
docker-compose build --no-cache --pull
docker-compose up -d
```

### Build Takes Too Long?

The Playwright browser installation can take 5-10 minutes on first build:

```dockerfile
# This step downloads Chromium (~150MB)
RUN playwright install chromium --with-deps
```

**This is normal!** Subsequent builds use Docker cache and are much faster.

### Out of Disk Space?

```bash
# Check disk usage
df -h

# Clean old Docker data
docker system df
docker system prune -af --volumes
```

## Success Indicators

When everything works, you should see:

```bash
$ docker-compose ps

NAME                       STATUS          PORTS
flight_monitor_api         Up 30 seconds   0.0.0.0:8000->8000/tcp
flight_monitor_beat        Up 30 seconds   
flight_monitor_db          Up 35 seconds   0.0.0.0:5433->5432/tcp
flight_monitor_frontend    Up 30 seconds   0.0.0.0:3000->80/tcp
flight_monitor_redis       Up 35 seconds   0.0.0.0:6380->6379/tcp
flight_monitor_worker      Up 30 seconds
```

All services should show `Up` status!

## Next Steps After Successful Build

1. **Access frontend**: http://localhost:3000
2. **Test API**: http://localhost:8000
3. **Add routes**: Use the frontend or API to add flight routes
4. **Check alerts**: Monitor Telegram/Email for price drop notifications

---

**Your Docker deployment is now configured for x86_64 (AMD64) Linux systems!** 🐧🚀

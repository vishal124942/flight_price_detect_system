# Docker Deployment - Quick Start Guide

## 🚀 Running with Full Colors and Modern UI

### First Time Setup or After Frontend Changes

If you're seeing no colors or the design looks broken, you need to rebuild the containers:

```bash
# Stop any running containers
docker-compose down

# Rebuild containers WITHOUT cache (important!)
docker-compose build --no-cache

# Start all services
docker-compose up -d
```

### Quick Restart (if no code changes)

```bash
docker-compose restart
```

### View Logs

```bash
# All services
docker-compose logs -f

# Just frontend
docker-compose logs -f frontend

# Just API
docker-compose logs -f api
```

### Stop Everything

```bash
docker-compose down
```

## 🎨 What You'll See

Once running, open your browser:

- **Frontend**: http://localhost:3000
  - Beautiful gradient dashboard
  - Modern animated UI with purple/indigo theme
  - Glassmorphism cards
  - Smooth hover effects
  - Professional charts and statistics

- **API**: http://localhost:8000
  - Backend API endpoints
  - API documentation at http://localhost:8000/docs

## 🔧 Troubleshooting

### Problem: No colors/styles showing

**Solution**: Rebuild without cache
```bash
docker-compose down
docker-compose build --no-cache frontend
docker-compose up -d
```

### Problem: "Cannot connect to API"

**Solution**: Make sure all services are running
```bash
docker-compose ps
```

All 6 services should show "Up" status:
- frontend
- api  
- worker
- beat
- db
- redis

### Problem: Database errors

**Solution**: Reset the database
```bash
docker-compose down -v
docker-compose up -d
```

## 📦 Services Overview

The application runs 6 containers:

1. **frontend** (port 3000) - React UI with Nginx
2. **api** (port 8000) - FastAPI backend
3. **worker** - Celery worker for background tasks
4. **beat** - Celery beat scheduler
5. **db** - PostgreSQL database
6. **redis** - Cache and message broker

## 🎯 Important Notes

- Always rebuild after pulling code changes: `docker-compose build --no-cache`
- The frontend container uses Nginx for production serving
- Environment variables are loaded from `.env` file
- Database persists in a Docker volume

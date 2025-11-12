# Final Deployment Instructions - x86_64 Linux

## 🔧 Architecture Fix Applied

The platform is now correctly specified **only in docker-compose.yml**, not in Dockerfiles (as recommended by Docker best practices).

---

## 🚀 Deploy on Your Linux System

### Step 1: Clean Everything

```bash
# Stop and remove all containers
docker-compose down -v

# Remove all Flight Monitor images
docker rmi $(docker images -q 'flight*') 2>/dev/null || true

# Clean build cache
docker builder prune -af

# Clean system
docker system prune -af
```

### Step 2: Verify Your System

```bash
# Check your architecture
uname -m
# Should output: x86_64

# Check Docker version
docker --version
docker-compose --version
```

### Step 3: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Minimum required:**
```bash
# Amadeus API
AMADEUS_API_KEY=your_key_here
AMADEUS_API_SECRET=your_secret_here

# Telegram (for alerts)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# SendGrid (for email alerts)
SENDGRID_API_KEY=your_sendgrid_key
SENDGRID_FROM_EMAIL=your_email@example.com
SENDGRID_TO_EMAIL=recipient@example.com
```

### Step 4: Build and Deploy

```bash
# Build all services (takes 5-10 minutes first time)
docker-compose build --no-cache --pull

# Start all services
docker-compose up -d

# Watch the startup logs
docker-compose logs -f
```

**Press Ctrl+C when you see all services running.**

---

## ✅ Verify Deployment

### Check Container Status

```bash
docker-compose ps
```

**Expected output:**
```
NAME                       STATUS          PORTS
flight_monitor_api         Up              0.0.0.0:8000->8000/tcp
flight_monitor_beat        Up              
flight_monitor_db          Up              0.0.0.0:5433->5432/tcp
flight_monitor_frontend    Up              0.0.0.0:3000->80/tcp
flight_monitor_redis       Up              0.0.0.0:6380->6379/tcp
flight_monitor_worker      Up
```

### Test API

```bash
curl http://localhost:8000
```

**Should return:**
```json
{"message":"Flight Price Monitor API"}
```

### Test Frontend

Open browser: **http://localhost:3000**

You should see:
- 🎨 Beautiful purple/indigo gradient UI
- 📊 Dashboard page
- ✈️ Routes management
- 🚨 Alerts page

---

## 🐛 Troubleshooting

### Still Getting "exec format error"?

This means Docker is still using cached ARM64 images. Run:

```bash
# Nuclear option - clean EVERYTHING
docker-compose down -v
docker system prune -af --volumes
docker builder prune -af

# Disable BuildKit temporarily
export DOCKER_BUILDKIT=0
export COMPOSE_DOCKER_CLI_BUILD=0

# Build again
docker-compose build --no-cache --pull
docker-compose up -d
```

### Frontend Build Fails?

```bash
# Check if package.json exists
ls -la frontend/package.json

# Rebuild just frontend
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

### Database Won't Start?

```bash
# Check PostgreSQL logs
docker-compose logs postgres

# Restart database
docker-compose restart postgres

# Wait 10 seconds for health check
sleep 10
docker-compose ps
```

### Worker Not Processing?

```bash
# Check worker logs
docker-compose logs celery_worker

# Verify Redis connection
docker exec -it flight_monitor_redis redis-cli ping
# Should return: PONG

# Restart worker
docker-compose restart celery_worker
```

---

## 📊 Monitor System

### View Real-Time Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

### Check Resource Usage

```bash
# Container resource usage
docker stats

# Disk usage
docker system df
```

### Access Database

```bash
# Connect to PostgreSQL
docker exec -it flight_monitor_db psql -U flight_monitor

# In psql:
\dt                    # List tables
\d monitored_routes    # Describe table
SELECT * FROM system_logs ORDER BY created_at DESC LIMIT 10;
```

---

## 🔄 Common Operations

### Restart All Services

```bash
docker-compose restart
```

### Restart Single Service

```bash
docker-compose restart api
```

### Update Code and Rebuild

```bash
# Pull latest code
git pull

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### View Environment Variables

```bash
docker-compose config
```

### Stop Everything

```bash
docker-compose down
```

### Stop and Remove All Data

```bash
docker-compose down -v
```

---

## 🎯 Production Deployment

### Use Production Compose File

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  api:
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
    restart: always
    
  celery_worker:
    command: celery -A app.workers.celery_app worker --concurrency=4 --loglevel=info
    restart: always
    
  celery_beat:
    restart: always
```

Deploy:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### Enable HTTPS with Nginx Reverse Proxy

```bash
# Install Nginx
sudo apt-get install nginx certbot python3-certbot-nginx

# Configure Nginx
sudo nano /etc/nginx/sites-available/flightmonitor
```

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/flightmonitor /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com
```

---

## ✅ Success Checklist

- ✅ All 6 containers showing "Up" status
- ✅ API returns JSON at http://localhost:8000
- ✅ Frontend loads at http://localhost:3000
- ✅ No architecture errors in logs
- ✅ Worker connected to Redis
- ✅ Beat scheduler running
- ✅ Can add routes via UI
- ✅ Price checks happening every 15 minutes

---

## 📚 Additional Resources

- **QUICK_START.md** - Quick deployment guide
- **DOCKER_FIX.md** - Architecture troubleshooting details
- **LINUX_DEPLOYMENT.md** - Native Linux deployment
- **FEATURES_SUMMARY.md** - All features explained
- **API_DOCUMENTATION.md** - API reference
- **FRONTEND_GUIDE.md** - Frontend user guide

---

## 🆘 Still Having Issues?

### Check Docker Installation

```bash
# Verify Docker is running
sudo systemctl status docker

# Check Docker info
docker info | grep -i architecture
# Should show: Architecture: x86_64
```

### Reset Docker

```bash
# Restart Docker daemon
sudo systemctl restart docker

# Clean everything
docker system prune -af --volumes
```

### Check System Requirements

```bash
# Free disk space (need at least 5GB)
df -h

# Available memory (need at least 4GB)
free -h

# CPU architecture
lscpu | grep Architecture
# Should show: x86_64
```

---

**Your Flight Price Monitor is ready to deploy on x86_64 Linux! 🚀**

Run the commands above step-by-step for a successful deployment.

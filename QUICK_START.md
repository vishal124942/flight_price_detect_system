# Quick Start Guide - Fixed for x86_64 Linux

## ✅ Issue Fixed!

The architecture mismatch has been resolved. Both `docker-compose.yml` and `frontend/Dockerfile` are now configured for **x86_64 (AMD64)** Linux systems.

---

## 🚀 Deploy in 3 Steps

### Step 1: Clean Previous Build

```bash
# Remove old containers and images
docker-compose down -v
docker system prune -af

# This ensures a fresh start
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit and add your API keys
nano .env
```

**Required credentials:**
```bash
# Amadeus API (for flight data)
AMADEUS_API_KEY=your_key_here
AMADEUS_API_SECRET=your_secret_here

# Telegram (for alerts)
TELEGRAM_BOT_TOKEN=your_token_here
TELEGRAM_CHAT_ID=your_chat_id_here

# SendGrid (for email alerts)
SENDGRID_API_KEY=your_key_here
SENDGRID_FROM_EMAIL=your_email@example.com
SENDGRID_TO_EMAIL=recipient@example.com
```

### Step 3: Build and Run

```bash
# Build all services (first time takes 5-10 minutes for Playwright/Chromium)
docker-compose build --no-cache

# Start all services
docker-compose up -d

# Check status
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

---

## ✅ Verify Deployment

### 1. Check API

```bash
curl http://localhost:8000
```

**Should return:**
```json
{"message":"Flight Price Monitor API"}
```

### 2. Check Frontend

Open in browser: **http://localhost:3000**

You should see:
- 🎨 Beautiful purple/indigo gradient UI
- 📊 Dashboard with stats
- ✈️ Routes management
- 🚨 Alerts page

### 3. View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

---

## 📋 What's Running

| Service | Description | Port | URL |
|---------|-------------|------|-----|
| **Frontend** | React web interface | 3000 | http://localhost:3000 |
| **API** | FastAPI backend | 8000 | http://localhost:8000 |
| **PostgreSQL** | Database | 5433 | Internal |
| **Redis** | Cache & message broker | 6380 | Internal |
| **Celery Worker** | Background tasks | - | Internal |
| **Celery Beat** | Task scheduler | - | Internal |

---

## 🧪 Test the System

### Add a Test Route (via API)

```bash
curl -X POST http://localhost:8000/routes \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "JFK",
    "destination": "LAX",
    "departure_date": "2025-12-15",
    "return_date": "2025-12-22",
    "cabin_class": "economy",
    "adults": 1,
    "drop_threshold": 20
  }'
```

### Or Use the Frontend

1. Go to **http://localhost:3000**
2. Click **"Routes"** in sidebar
3. Click **"Add New Route"** button
4. Fill in the form:
   - Origin: JFK
   - Destination: LAX
   - Departure: 2025-12-15
   - Return: 2025-12-22
   - Alert Threshold: 20%
5. Click **"Add Route"**

### Watch for Alerts

The system will:
1. ✅ Check prices every 15 minutes (configurable)
2. ✅ Compare against 30-day baseline
3. ✅ Detect price drops > 20%
4. ✅ Send Telegram + Email alerts
5. ✅ Display alerts in dashboard

---

## 🔧 Common Commands

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Rebuild After Code Changes
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### View Database
```bash
docker exec -it flight_monitor_db psql -U flight_monitor
```

### Check Worker Status
```bash
docker-compose logs -f celery_worker
```

---

## 🐛 Troubleshooting

### Services Not Starting?

```bash
# Check logs
docker-compose logs

# Check specific service
docker-compose logs api
```

### Database Connection Error?

```bash
# Restart database
docker-compose restart postgres

# Wait for health check
docker-compose ps
```

### Playwright/Chromium Issues?

The first build downloads **Chromium browser** (~150MB). This is normal and takes 5-10 minutes.

```bash
# If it fails, rebuild with no cache
docker-compose build --no-cache --pull
```

### Port Already in Use?

```bash
# Find process using port
sudo lsof -i :8000

# Or change port in docker-compose.yml
ports:
  - "9000:8000"  # Use port 9000 instead
```

---

## 📊 Monitoring

### Check System Logs (Database)

```bash
# Connect to database
docker exec -it flight_monitor_db psql -U flight_monitor

# Query logs
SELECT * FROM system_logs ORDER BY created_at DESC LIMIT 20;

# Check errors
SELECT * FROM system_logs WHERE level = 'ERROR';
```

### Check Price History

```bash
# In database
SELECT * FROM price_history ORDER BY checked_at DESC LIMIT 10;
```

### Check Alerts

```bash
# In database
SELECT * FROM price_alerts WHERE is_sent = true ORDER BY sent_at DESC;
```

---

## 🎯 Architecture Details

Your system is configured for:

- ✅ **x86_64 (AMD64)** - Intel/AMD processors
- ✅ **Linux** - Ubuntu, Debian, CentOS, Fedora
- ✅ **Cloud servers** - AWS, DigitalOcean, Linode, Hetzner
- ✅ **Web scraping enabled** - Playwright with Chromium
- ✅ **Multi-API fallback** - Kiwi, Amadeus, Duffel + scraper

---

## 📚 Documentation Files

- **`LINUX_DEPLOYMENT.md`** - Complete Linux deployment guide
- **`DOCKER_FIX.md`** - Architecture troubleshooting
- **`FEATURES_SUMMARY.md`** - All features explained
- **`setup_linux.sh`** - Native Linux installation script
- **`README.md`** - Main documentation
- **`API_DOCUMENTATION.md`** - API endpoints
- **`FRONTEND_GUIDE.md`** - Frontend user guide

---

## ✅ Success Indicators

**You're all set when you see:**

1. ✅ All 6 containers showing `Up` status
2. ✅ API returns JSON response
3. ✅ Frontend loads with purple gradient UI
4. ✅ Worker logs show "Connected to Redis"
5. ✅ Beat scheduler shows "beat: Starting..."

---

**Your Flight Price Monitor is ready to track flights! 🚀✈️**

Visit: **http://localhost:3000** to get started!

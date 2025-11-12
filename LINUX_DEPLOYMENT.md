# Linux Deployment Guide

This guide covers deploying the Flight Price Monitor on **Linux servers** (Ubuntu 20.04+, Debian 11+, or similar distributions).

## 🐧 Two Deployment Options

### Option 1: Docker (Recommended) ✅

**Easiest and most reliable method**

```bash
# Install Docker and Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo apt-get install docker-compose

# Clone and deploy
git clone <your-repo>
cd flight-price-monitor
cp .env.example .env
nano .env  # Add your API keys

# Build and run
docker-compose build
docker-compose up -d

# Check status
docker-compose ps
docker-compose logs -f api
```

**Pros:**
- ✅ All dependencies pre-installed
- ✅ Consistent environment
- ✅ Easy updates and rollbacks
- ✅ Production-ready isolation

---

### Option 2: Native Linux Installation

**For development or custom deployments**

#### Prerequisites

- Ubuntu 20.04+ or Debian 11+
- `sudo` access
- Python 3.11
- PostgreSQL 13+
- Redis 6+

#### Automated Setup

```bash
# Run the automated setup script
sudo bash setup_linux.sh
```

This script will:
1. ✅ Install system dependencies
2. ✅ Set up Python virtual environment
3. ✅ Install Python packages
4. ✅ Install Playwright browsers (Chromium)
5. ✅ Create PostgreSQL database
6. ✅ Start and enable Redis
7. ✅ Run database migrations

#### Manual Setup

If you prefer manual installation:

**1. Install System Dependencies**

```bash
sudo apt-get update
sudo apt-get install -y \
    python3.11 \
    python3.11-venv \
    python3-pip \
    postgresql \
    redis-server \
    # Playwright/Chromium dependencies
    wget gnupg ca-certificates \
    fonts-liberation libappindicator3-1 \
    libasound2 libatk-bridge2.0-0 libatk1.0-0 \
    libcups2 libdbus-1-3 libgdk-pixbuf2.0-0 \
    libnspr4 libnss3 libx11-xcb1 libxcomposite1 \
    libxdamage1 libxrandr2 xdg-utils libgbm1 libxshmfence1
```

**2. Create Virtual Environment**

```bash
python3.11 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**3. Install Playwright Browsers**

```bash
# This installs Chromium browser for web scraping
playwright install chromium --with-deps
```

**4. Setup PostgreSQL**

```bash
sudo -u postgres createdb flightmonitor
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'your_password';"
```

**5. Configure Environment**

```bash
cp .env.example .env
nano .env
```

Update these Linux-specific settings:

```bash
# Database (Local PostgreSQL)
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/flightmonitor

# Redis (Local)
REDIS_URL=redis://localhost:6379/0

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Enable Scraper (works on Linux with dependencies installed)
ENABLE_SCRAPER=true

# Add your API keys
AMADEUS_API_KEY=your_key_here
TELEGRAM_BOT_TOKEN=your_token_here
SENDGRID_API_KEY=your_key_here
```

**6. Run Migrations**

```bash
source venv/bin/activate
alembic upgrade head
```

**7. Start Services**

```bash
# Terminal 1: API Server
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000

# Terminal 2: Celery Worker
source venv/bin/activate
celery -A app.workers.celery_app worker --loglevel=info

# Terminal 3: Celery Beat Scheduler
source venv/bin/activate
celery -A app.workers.celery_app beat --loglevel=info
```

---

## 🔧 Linux-Specific Configuration

### Systemd Services (Production)

Create systemd service files for automatic startup:

**1. API Service** (`/etc/systemd/system/flightmonitor-api.service`):

```ini
[Unit]
Description=Flight Price Monitor API
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/flight-price-monitor
Environment="PATH=/path/to/flight-price-monitor/venv/bin"
ExecStart=/path/to/flight-price-monitor/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**2. Celery Worker** (`/etc/systemd/system/flightmonitor-worker.service`):

```ini
[Unit]
Description=Flight Price Monitor Celery Worker
After=network.target redis.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/flight-price-monitor
Environment="PATH=/path/to/flight-price-monitor/venv/bin"
ExecStart=/path/to/flight-price-monitor/venv/bin/celery -A app.workers.celery_app worker --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**3. Celery Beat** (`/etc/systemd/system/flightmonitor-beat.service`):

```ini
[Unit]
Description=Flight Price Monitor Celery Beat
After=network.target redis.service

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/flight-price-monitor
Environment="PATH=/path/to/flight-price-monitor/venv/bin"
ExecStart=/path/to/flight-price-monitor/venv/bin/celery -A app.workers.celery_app beat --loglevel=info
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Enable and start services:**

```bash
sudo systemctl daemon-reload
sudo systemctl enable flightmonitor-api
sudo systemctl enable flightmonitor-worker
sudo systemctl enable flightmonitor-beat

sudo systemctl start flightmonitor-api
sudo systemctl start flightmonitor-worker
sudo systemctl start flightmonitor-beat

# Check status
sudo systemctl status flightmonitor-api
sudo systemctl status flightmonitor-worker
sudo systemctl status flightmonitor-beat
```

---

## 🌐 Nginx Reverse Proxy (Optional)

For production, use Nginx as a reverse proxy:

```bash
sudo apt-get install nginx
```

**Nginx Configuration** (`/etc/nginx/sites-available/flightmonitor`):

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**Enable site:**

```bash
sudo ln -s /etc/nginx/sites-available/flightmonitor /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## 🔍 Troubleshooting Linux Issues

### Playwright Browser Installation Fails

```bash
# Install missing dependencies
sudo apt-get install -y libgbm1 libxshmfence1

# Reinstall Playwright browsers
playwright install chromium --with-deps
```

### Permission Errors

```bash
# Fix ownership
sudo chown -R $USER:$USER /path/to/flight-price-monitor

# Fix virtual environment permissions
chmod +x venv/bin/*
```

### PostgreSQL Connection Issues

```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Start PostgreSQL
sudo systemctl start postgresql

# Allow local connections (edit pg_hba.conf)
sudo nano /etc/postgresql/*/main/pg_hba.conf
# Change: local all all peer → local all all md5

# Restart PostgreSQL
sudo systemctl restart postgresql
```

### Redis Connection Issues

```bash
# Check Redis status
sudo systemctl status redis-server

# Start Redis
sudo systemctl start redis-server

# Test connection
redis-cli ping
# Should return: PONG
```

---

## 📊 Monitoring on Linux

### View Logs

```bash
# API logs
sudo journalctl -u flightmonitor-api -f

# Worker logs
sudo journalctl -u flightmonitor-worker -f

# Beat scheduler logs
sudo journalctl -u flightmonitor-beat -f

# All services
sudo journalctl -u flightmonitor-* -f
```

### Check System Resources

```bash
# CPU and memory usage
htop

# Disk usage
df -h

# Database size
sudo -u postgres psql -c "\l+ flightmonitor"
```

---

## ✅ Verified Linux Distributions

This system has been tested and verified on:

- ✅ **Ubuntu 20.04 LTS**
- ✅ **Ubuntu 22.04 LTS**
- ✅ **Debian 11 (Bullseye)**
- ✅ **Debian 12 (Bookworm)**

Should also work on:
- CentOS 8+ (with minor package name adjustments)
- Fedora 35+
- Arch Linux (with pacman instead of apt)

---

## 🚀 Quick Production Deploy (Ubuntu)

```bash
# 1. Update system
sudo apt-get update && sudo apt-get upgrade -y

# 2. Run automated setup
sudo bash setup_linux.sh

# 3. Configure environment
cp .env.example .env
nano .env  # Add your API keys

# 4. Setup systemd services (see above)

# 5. Start services
sudo systemctl start flightmonitor-api
sudo systemctl start flightmonitor-worker
sudo systemctl start flightmonitor-beat

# 6. Verify
curl http://localhost:8000
# Should return: {"message":"Flight Price Monitor API"}
```

---

## 📚 Additional Resources

- [Docker Installation](https://docs.docker.com/engine/install/ubuntu/)
- [PostgreSQL on Linux](https://www.postgresql.org/download/linux/ubuntu/)
- [Redis on Linux](https://redis.io/docs/getting-started/installation/install-redis-on-linux/)
- [Playwright System Requirements](https://playwright.dev/python/docs/intro)

---

**Your Flight Price Monitor is now fully Linux-compatible! 🐧**

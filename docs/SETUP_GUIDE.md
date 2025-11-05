# Setup Guide - Flight Price Monitor

Complete step-by-step guide to get the Flight Price Monitor running.

## Prerequisites

1. **Docker & Docker Compose**
   - Docker Engine 20.10+
   - Docker Compose 2.0+
   - Verify: `docker --version && docker-compose --version`

2. **API Keys** (at least one flight API)
   - Kiwi/Tequila: https://tequila.kiwi.com/portal/login
   - Amadeus: https://developers.amadeus.com/
   - Duffel: https://duffel.com/

3. **Alert Providers** (optional but recommended)
   - Telegram: Create bot via @BotFather
   - SendGrid: https://sendgrid.com/
   - Resend: https://resend.com/

## Step 1: Get API Keys

### Kiwi/Tequila API
1. Sign up at https://tequila.kiwi.com/
2. Navigate to API Keys section
3. Create new API key
4. Copy the key for `.env` file

### Amadeus API
1. Sign up at https://developers.amadeus.com/
2. Create a new app
3. Note down API Key and API Secret
4. Start with test environment, switch to production when ready

### Duffel API
1. Sign up at https://duffel.com/
2. Generate API token from dashboard
3. Copy token for `.env` file

### Telegram Bot (for alerts)
1. Open Telegram and search for @BotFather
2. Send `/newbot` command
3. Follow instructions to create bot
4. Copy the bot token
5. Get your chat ID: 
   - Message your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find "chat":{"id": YOUR_CHAT_ID}

### SendGrid (for email alerts)
1. Sign up at https://sendgrid.com/
2. Navigate to Settings > API Keys
3. Create new API key with Mail Send permissions
4. Copy key for `.env` file

## Step 2: Clone and Configure

```bash
# Clone repository
git clone <repository-url>
cd flight-price-monitor

# Copy environment template
cp .env.example .env

# Edit configuration
nano .env  # or use your preferred editor
```

## Step 3: Configure Environment

Edit `.env` file with your credentials:

```bash
# Database (auto-configured by Docker)
DATABASE_URL=postgresql://flight_monitor:changeme@postgres:5432/flight_monitor
POSTGRES_USER=flight_monitor
POSTGRES_PASSWORD=changeme
POSTGRES_DB=flight_monitor

# Redis (auto-configured by Docker)
REDIS_URL=redis://redis:6379/0

# Flight APIs - Add at least one
KIWI_API_KEY=your_kiwi_key_here
AMADEUS_API_KEY=your_amadeus_key_here
AMADEUS_API_SECRET=your_amadeus_secret_here
DUFFEL_API_TOKEN=your_duffel_token_here

# Telegram Alerts
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# Email Alerts
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=SG.xxxxxxxxxxxxx
EMAIL_FROM=alerts@yourdomain.com
EMAIL_TO=you@email.com

# Webhook Alerts
WEBHOOK_URL=https://your-webhook.com/alerts

# Monitoring Configuration
MONITOR_INTERVAL_MINUTES=15
MIN_DROP_THRESHOLD=15
ERROR_FARE_THRESHOLD=40
BASELINE_DAYS=30
```

## Step 4: Start Services

```bash
# Start all services in background
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

Expected output:
```
NAME                      COMMAND                  SERVICE             STATUS
flight_monitor_api        "uvicorn app.main:ap…"   api                 running
flight_monitor_beat       "celery -A app.worke…"   celery_beat         running
flight_monitor_db         "docker-entrypoint.s…"   postgres            running
flight_monitor_redis      "docker-entrypoint.s…"   redis               running
flight_monitor_worker     "celery -A app.worke…"   celery_worker       running
```

## Step 5: Verify Installation

### Check API Health
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-05T17:00:00.000000"
}
```

### Access API Documentation
Open browser: http://localhost:8000/docs

### Check Database
```bash
docker-compose exec postgres psql -U flight_monitor -d flight_monitor -c "\dt"
```

Should show tables: `monitored_routes`, `price_history`, `price_alerts`, `price_baselines`

### Check Celery Worker
```bash
docker-compose logs celery_worker | grep "ready"
```

Should see: `celery@<hostname> ready.`

## Step 6: Create Your First Monitored Route

Using curl:
```bash
curl -X POST http://localhost:8000/api/v1/routes \
  -H "Content-Type: application/json" \
  -d '{
    "origin": "NYC",
    "destination": "LON",
    "departure_date": "2025-12-15T00:00:00Z",
    "return_date": "2025-12-22T00:00:00Z",
    "cabin_class": "economy",
    "adults": 2,
    "drop_threshold": 20.0
  }'
```

Or using the API docs at http://localhost:8000/docs

## Step 7: Monitor and Test

### Watch Logs
```bash
# All logs
docker-compose logs -f

# Just worker (where monitoring happens)
docker-compose logs -f celery_worker
```

### Check Alerts
```bash
# List all alerts
curl http://localhost:8000/api/v1/alerts

# Get specific route alerts
curl "http://localhost:8000/api/v1/alerts?route_id=1"
```

### Manual Trigger (for testing)
```bash
docker-compose exec celery_worker celery -A app.workers.celery_app call app.workers.tasks.monitor_route --args='[1]'
```

## Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs

# Restart specific service
docker-compose restart api

# Rebuild and restart
docker-compose up -d --build
```

### Database connection errors
```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Check database logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d
```

### No flights found
- Verify API keys are correct in `.env`
- Check API quotas/limits
- Ensure airport codes are valid IATA codes (3 letters)
- Try different routes

### Alerts not sending
```bash
# Check Telegram bot token
curl https://api.telegram.org/bot<YOUR_TOKEN>/getMe

# Check Celery worker logs
docker-compose logs celery_worker | grep -i error

# Verify environment variables loaded
docker-compose exec api env | grep TELEGRAM
```

## Advanced Configuration

### Change Monitor Interval

Edit `.env`:
```bash
MONITOR_INTERVAL_MINUTES=5  # Check every 5 minutes
```

Restart beat scheduler:
```bash
docker-compose restart celery_beat
```

### Add More Routes Programmatically

Create `add_routes.py`:
```python
import requests

routes = [
    {"origin": "LAX", "destination": "TYO", "departure_date": "2025-12-20T00:00:00Z"},
    {"origin": "SFO", "destination": "LHR", "departure_date": "2025-12-25T00:00:00Z"},
]

for route in routes:
    response = requests.post("http://localhost:8000/api/v1/routes", json=route)
    print(f"Added route: {response.json()}")
```

### Scale Workers

Edit `docker-compose.yml`:
```yaml
celery_worker:
  deploy:
    replicas: 3  # Run 3 worker instances
```

## Production Checklist

- [ ] Change PostgreSQL password
- [ ] Set SESSION_SECRET to random string
- [ ] Use production API keys (not test/sandbox)
- [ ] Configure SSL/TLS for API
- [ ] Set up log aggregation
- [ ] Configure database backups
- [ ] Set up monitoring/alerting
- [ ] Configure firewall rules
- [ ] Test disaster recovery
- [ ] Document runbook procedures

## Next Steps

1. Add more routes to monitor
2. Configure alert thresholds per route
3. Set up monitoring dashboard
4. Configure backup strategy
5. Review and optimize performance
6. Set up production deployment

## Support

For issues or questions, refer to the main README.md or contact the development team.

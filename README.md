# Flight Price Monitor - Global Price Drop & Error Fare Detector

A standalone, production-ready system that monitors flight prices across multiple APIs, detects significant price drops and mistake fares, and sends real-time alerts through multiple channels.

## Features

- **Modern Web Interface**: React-based dashboard for managing routes and viewing alerts
- **Multi-API Integration**: Aggregates flight data from Kiwi/Tequila, Amadeus, and Duffel APIs with intelligent fallback
- **Smart Price Analysis**: 
  - Historical baseline calculation using configurable rolling windows
  - Abnormal price drop detection with customizable thresholds
  - Error fare identification (40-70% below average prices)
  - Confidence scoring based on data quality
- **Multi-Channel Alerts**: 
  - Telegram bot notifications
  - Email alerts (SendGrid/Resend)
  - Webhook dispatching
- **REST API**: Full-featured API for managing monitored routes and retrieving alerts
- **Automated Monitoring**: Celery-based scheduler for continuous price checks
- **Docker Ready**: Complete Docker Compose setup with all services
- **PostgreSQL + Redis**: Robust data persistence and caching layer

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Flight Price Monitor                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐      ┌────────────────┐                   │
│  │  FastAPI API │      │ Celery Workers │                   │
│  │   (Port 8000)│      │  & Beat Scheduler│                 │
│  └──────┬───────┘      └────────┬───────┘                   │
│         │                       │                             │
│         ├───────────────────────┴────────────┐               │
│         │                                     │               │
│  ┌──────▼────────┐                    ┌──────▼────────┐     │
│  │  PostgreSQL   │                    │     Redis     │     │
│  │  (Price DB)   │                    │ (Cache/Broker)│     │
│  └───────────────┘                    └───────────────┘     │
│                                                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │             Flight API Aggregator                      │  │
│  ├───────────────┬─────────────┬─────────────────────────┤  │
│  │   Kiwi/Tequila│   Amadeus   │       Duffel            │  │
│  └───────────────┴─────────────┴─────────────────────────┘  │
│                                                               │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              Alert Dispatchers                         │  │
│  ├───────────────┬─────────────┬─────────────────────────┤  │
│  │   Telegram    │    Email    │      Webhook            │  │
│  └───────────────┴─────────────┴─────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, React Router
- **Backend**: Python 3.11, FastAPI, SQLAlchemy, Celery
- **Database**: PostgreSQL (with Alembic migrations)
- **Cache/Queue**: Redis
- **APIs**: Kiwi/Tequila, Amadeus, Duffel
- **Alerts**: python-telegram-bot, SendGrid/Resend, httpx
- **Deployment**: Docker + Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- API keys for at least one flight API (Kiwi, Amadeus, or Duffel)
- (Optional) Telegram bot token, Email provider keys, Webhook URL

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd flight-price-monitor
```

2. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

3. **Start all services**
```bash
docker-compose up -d
```

4. **Access the application**
- Frontend Dashboard: http://localhost:3000
- API: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Configuration

Edit `.env` file with your credentials:

#### Required Configuration
```bash
DATABASE_URL=postgresql://flight_monitor:changeme@postgres:5432/flight_monitor
REDIS_URL=redis://redis:6379/0
```

#### Flight APIs (at least one required)
```bash
KIWI_API_KEY=your_kiwi_api_key
AMADEUS_API_KEY=your_amadeus_key
AMADEUS_API_SECRET=your_amadeus_secret
DUFFEL_API_TOKEN=your_duffel_token
```

#### Alert Channels (all optional)
```bash
# Telegram
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# Email (choose SendGrid or Resend)
EMAIL_PROVIDER=sendgrid
SENDGRID_API_KEY=your_sendgrid_key
EMAIL_FROM=alerts@yourdomain.com
EMAIL_TO=recipient@email.com

# Webhook
WEBHOOK_URL=https://your-endpoint.com/alerts
```

#### Price Analysis Settings
```bash
MIN_DROP_THRESHOLD=15          # Minimum % drop to trigger alert
ERROR_FARE_THRESHOLD=40        # % below average for error fare
BASELINE_DAYS=30               # Days of history for baseline
MONITOR_INTERVAL_MINUTES=15    # Check interval
```

## API Endpoints

### Routes

**Create Monitored Route**
```bash
POST /api/v1/routes
Content-Type: application/json

{
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15T00:00:00Z",
  "return_date": "2025-12-22T00:00:00Z",
  "cabin_class": "economy",
  "adults": 2,
  "drop_threshold": 20.0
}
```

**List Monitored Routes**
```bash
GET /api/v1/routes?active_only=true
```

**Get Route Details**
```bash
GET /api/v1/routes/{route_id}
```

**Delete Route**
```bash
DELETE /api/v1/routes/{route_id}
```

### Alerts

**List Alerts**
```bash
GET /api/v1/alerts?route_id=1&limit=50
```

**Get Alert Details**
```bash
GET /api/v1/alerts/{alert_id}
```

### Health

**Health Check**
```bash
GET /api/v1/health
```

## Database Schema

### Tables

1. **monitored_routes**: Flight routes to monitor
2. **price_history**: Historical price data for baseline calculation
3. **price_alerts**: Generated alerts with details
4. **price_baselines**: Calculated average, min, max prices

### Migrations

Create a new migration:
```bash
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

## Alert Payload

Alerts include comprehensive information:

```json
{
  "id": 123,
  "alert_type": "error_fare",
  "origin": "NYC",
  "destination": "LON",
  "departure_date": "2025-12-15",
  "return_date": "2025-12-22",
  "airline": "BA",
  "new_price": 350.00,
  "old_price": 650.00,
  "drop_percentage": 46.2,
  "currency": "USD",
  "booking_url": "https://booking-link.com",
  "channels_sent": ["telegram", "email", "webhook"]
}
```

## Testing

Run tests:
```bash
pytest tests/ -v
```

Run with coverage:
```bash
pytest tests/ --cov=app --cov-report=html
```

## Development

### Local Setup (without Docker)

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set environment variables:
```bash
export DATABASE_URL=postgresql://user:pass@localhost/flight_monitor
export REDIS_URL=redis://localhost:6379/0
```

3. Run migrations:
```bash
alembic upgrade head
```

4. Start API server:
```bash
uvicorn app.main:app --reload
```

5. Start Celery worker:
```bash
celery -A app.workers.celery_app worker --loglevel=info
```

6. Start Celery beat (scheduler):
```bash
celery -A app.workers.celery_app beat --loglevel=info
```

## Monitoring & Logs

### View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f api
docker-compose logs -f celery_worker
docker-compose logs -f celery_beat
```

### Database Access

```bash
docker-compose exec postgres psql -U flight_monitor -d flight_monitor
```

### Redis CLI

```bash
docker-compose exec redis redis-cli
```

## Production Deployment

1. Update `.env` with production credentials
2. Set secure passwords for PostgreSQL
3. Configure proper logging (remove DEBUG level)
4. Set up SSL/TLS for API endpoints
5. Configure firewall rules
6. Set up monitoring and alerting
7. Configure backup strategy for PostgreSQL

## Troubleshooting

### No flights found
- Verify API keys are correct
- Check API rate limits
- Ensure airport codes are valid IATA codes

### Alerts not sending
- Verify alert channel credentials (Telegram, Email, Webhook)
- Check Celery worker logs for errors
- Ensure Redis is running

### Database connection errors
- Verify PostgreSQL is running
- Check DATABASE_URL format
- Ensure database exists and user has permissions

## License

Proprietary - Built for client delivery

## Support

For issues or questions, contact the development team.

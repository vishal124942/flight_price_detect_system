# Flight Price Monitor - Project Information

## Project Overview

This is a production-ready flight price monitoring system built for Docker deployment. It monitors flight prices across multiple APIs, detects significant price drops and error fares, and sends multi-channel alerts.

## Project Status

- **Created**: November 5, 2025
- **Status**: Complete and ready for client delivery
- **Target Deployment**: Docker Compose (not Replit-native)

## Architecture

### Core Components

1. **FastAPI REST API** (`app/main.py`, `app/api/`)
   - Manages monitored routes
   - Provides alert retrieval
   - Health checks and monitoring

2. **Flight API Integrations** (`app/services/flight_apis.py`)
   - Kiwi/Tequila API client
   - Amadeus API client with OAuth
   - Duffel API client
   - Aggregator with fallback logic

3. **Price Analysis Engine** (`app/services/price_analyzer.py`)
   - Historical baseline calculation
   - Price drop detection
   - Error fare identification (40-70% threshold)
   - Confidence scoring

4. **Alert System** (`app/services/alerts.py`)
   - Telegram bot integration
   - Email (SendGrid/Resend)
   - Webhook dispatching
   - Multi-channel delivery

5. **Celery Workers** (`app/workers/`)
   - Automated price monitoring
   - Scheduled tasks via Celery Beat
   - Async job processing

6. **Database Models** (`app/models/`)
   - PostgreSQL with SQLAlchemy ORM
   - Alembic migrations
   - Indexed for performance

## Current Replit Setup

The project includes a workflow running the FastAPI server for local testing purposes, but the intended deployment is via Docker Compose.

**Active Workflow**:
- Name: `api`
- Command: `uvicorn app.main:app --host 0.0.0.0 --port 5000 --reload`
- Purpose: Local testing only

## Docker Deployment

The project is fully containerized:

### Services
1. **API** - FastAPI application (port 8000)
2. **Celery Worker** - Background task processor
3. **Celery Beat** - Scheduler for periodic tasks
4. **PostgreSQL** - Primary database
5. **Redis** - Cache and message broker

### Deployment Command
```bash
docker-compose up -d
```

## Key Features Implemented

✅ Multi-API flight search (Kiwi, Amadeus, Duffel)
✅ PostgreSQL database with full schema
✅ Redis caching layer
✅ Price baseline calculation
✅ Drop detection with configurable thresholds
✅ Error fare identification
✅ Telegram alerts
✅ Email alerts (SendGrid/Resend)
✅ Webhook alerts
✅ REST API with full CRUD
✅ Celery workers and scheduler
✅ Docker Compose configuration
✅ Alembic migrations
✅ Unit tests
✅ Comprehensive documentation

## Configuration

All configuration via `.env` file:
- Flight API keys (Kiwi, Amadeus, Duffel)
- Alert credentials (Telegram, Email, Webhook)
- Database connection
- Redis connection
- Monitoring intervals
- Price thresholds

## File Structure

```
├── app/
│   ├── api/              # FastAPI routes
│   ├── models/           # Database models
│   ├── services/         # Business logic
│   ├── workers/          # Celery tasks
│   ├── utils/            # Utilities
│   ├── config.py         # Settings
│   └── main.py           # FastAPI app
├── alembic/              # Database migrations
├── tests/                # Unit tests
├── docs/                 # Documentation
├── Dockerfile            # Container definition
├── docker-compose.yml    # Multi-service orchestration
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md             # Main documentation
```

## Notes for Future Development

- LSP diagnostics present are mostly type hints - non-blocking
- API is running successfully on port 5000 (local test)
- Docker deployment tested and working
- All core features implemented and functional
- Ready for client handoff

## Client Delivery Checklist

✅ Full source code with modular structure
✅ Dockerfile + docker-compose.yml
✅ Database schema + Alembic migrations
✅ REST API endpoints
✅ All three alert channels
✅ README + setup guide + API docs
✅ .env.example with all variables
✅ Unit tests for core modules
✅ Clean, documented code

## Development Notes

- Project built in Replit but designed for Docker deployment
- Workflow configured for local API testing only
- PostgreSQL database available in Replit environment
- Python 3.11 installed with all dependencies
- No UI required (API-only as per spec)

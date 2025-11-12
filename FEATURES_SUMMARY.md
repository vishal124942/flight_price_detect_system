# Flight Price Monitor - Complete Feature Summary

## ✅ All Requested Features Implemented

### 1. **Multi-API Flight Search with Fallback** ✅

**Location**: `app/services/flight_apis.py`

```python
class FlightAPIAggregator:
    def __init__(self, enable_scraper=True, proxies=None):
        self.apis = [
            KiwiAPI(),       # Primary
            AmadeusAPI(),    # Secondary  
            Duffel API()     # Tertiary
        ]
        self.scraper = ScraperWithFallback(proxies)  # Fallback when ALL APIs fail
```

**How it works**:
1. Queries all 3 APIs in parallel
2. Aggregates results and sorts by price
3. **Only triggers scraper when ALL APIs fail** (not just empty results)
4. Returns combined flights from all sources

---

### 2. **Web Scraping Fallback** ✅

**Location**: `app/services/web_scraper.py`

**Features**:
- **Only activates when all APIs fail** (verified by architect review)
- Uses Playwright for headless browser automation
- Scrapes Google Flights with actual route parameters (origin, destination, dates)
- **Proxy rotation support** for avoiding rate limits
- **Retry logic** with exponential backoff (3 attempts default)
- Random user-agent rotation

**Configuration** (`.env`):
```bash
ENABLE_SCRAPER=true
SCRAPER_PROXIES=http://proxy1:8080,http://proxy2:8080
```

**Example Code**:
```python
class FlightScraper:
    max_retries = 3
    retry_delay = 2  # seconds
    
    async def search_flights(self, origin, destination, date, ...):
        for attempt in range(self.max_retries):
            try:
                # Exponential backoff: 2s, 4s, 8s
                delay = self.retry_delay * (2 ** attempt)
                # ... scraping logic with proxy rotation
            except Exception:
                await asyncio.sleep(delay)
```

---

### 3. **Complete Database Schema** ✅

**Location**: `app/models/`

**Tables Implemented**:

#### 📍 `monitored_routes` - Monitor Configuration
```sql
- id, origin, destination
- departure_date, return_date
- cabin_class, adults, children, infants
- drop_threshold (alert trigger %)
- is_active, created_at, updated_at
```

#### 💰 `price_history` - Price Snapshots
```sql
- id, route_id, price, currency
- airline, flight_number, booking_url
- api_source (tracks which API/scraper)
- raw_data (JSON - full API response)
- checked_at (timestamp)
```

#### 📊 `price_baselines` - Statistical Baselines
```sql
- id, route_id
- average_price, min_price, max_price
- sample_count (data quality indicator)
- calculated_at, updated_at
```

#### 🚨 `price_alerts` - Alert Records
```sql
- id, route_id, alert_type
- old_price, new_price, drop_percentage
- airline, booking_url, message
- channels_sent (JSON array: ['telegram', 'email'])
- is_sent, sent_at
```

#### 📝 `system_logs` - System Activity Logs
```sql
- id, level (INFO/WARNING/ERROR)
- service (monitor_task, price_check, alert_sent)
- message, details (JSON)
- created_at
```

**Indices for Performance**:
- `idx_route_lookup` - Fast route queries
- `idx_price_lookup` - Price history retrieval
- `idx_alert_status` - Unsent alerts
- `idx_log_lookup` - Log filtering

---

### 4. **Baseline Price Logic** ✅

**Location**: `app/services/price_analyzer.py`

```python
class PriceAnalyzer:
    def calculate_baseline(self, route_id):
        # Uses last 30 days of price history (configurable)
        cutoff = datetime.now() - timedelta(days=30)
        history = query(PriceHistory).filter(checked_at >= cutoff)
        
        baseline.average_price = mean(prices)
        baseline.min_price = min(prices)
        baseline.max_price = max(prices)
        baseline.sample_count = len(prices)  # For confidence scoring
```

**Configuration**:
```python
BASELINE_DAYS = 30  # Rolling window in .env
```

---

### 5. **Price Drop Detection** ✅

**Location**: `app/services/price_analyzer.py`

```python
def detect_price_drop(self, route_id, current_price):
    baseline = get_baseline(route_id)
    recent_avg = get_recent_5_prices()
    
    # Multiple detection methods
    drop_from_baseline = ((baseline.avg - current) / baseline.avg) * 100
    drop_from_recent = ((recent_avg - current) / recent_avg) * 100
    drop_from_min = ((baseline.min - current) / baseline.min) * 100
    
    # Alert if threshold exceeded
    if drop_from_baseline >= route.drop_threshold:
        return {
            "alert_type": "price_drop",
            "drop_percentage": drop_from_baseline,
            "confidence": calculate_confidence(...)
        }
```

**Configurable per route**:
```python
route.drop_threshold = 20  # Alert on 20%+ drops
```

---

### 6. **Error Fare Flagging** ✅

**Location**: `app/services/price_analyzer.py`

```python
def detect_price_drop(self, route_id, current_price):
    drop_from_baseline = calculate_drop()
    
    # Error fare = 40-70% below average (configurable)
    is_error_fare = drop_from_baseline >= settings.ERROR_FARE_THRESHOLD
    
    if is_error_fare:
        return {
            "alert_type": "error_fare",  # Different alert type!
            "confidence": 0.9,  # High confidence for extreme drops
            ...
        }
```

**Configuration** (`.env`):
```bash
ERROR_FARE_THRESHOLD=40.0  # 40% = likely mistake fare
```

**Confidence Scoring**:
- More samples = higher confidence
- Extreme drops (>70%) = confidence boost
- <3 samples = low confidence (0.3)

---

### 7. **Configurable Scan Interval** ✅

**Location**: `app/workers/celery_app.py` + `app/config.py`

**Celery Beat Schedule**:
```python
beat_schedule = {
    'monitor-prices': {
        'task': 'monitor_prices',
        'schedule': timedelta(minutes=settings.MONITOR_INTERVAL_MINUTES),
    }
}
```

**Configuration** (`.env`):
```bash
MONITOR_INTERVAL_MINUTES=15  # Check every 15 minutes
```

**Queue-Based Processing**:
- Celery workers process routes asynchronously
- Redis as message broker
- Scales horizontally (add more workers)

---

### 8. **Multi-Channel Alerts** ✅

**Location**: `app/services/alerts.py`

**Channels**:
1. **Telegram** - Instant bot notifications
2. **Email** - SendGrid or Resend
3. **Webhook** - POST to custom endpoint

**Alert Flow**:
```python
async def send_alert(self, alert_data):
    channels_sent = []
    
    if telegram_enabled:
        await send_telegram(alert_data)
        channels_sent.append("telegram")
    
    if email_enabled:
        await send_email(alert_data)
        channels_sent.append("email")
    
    if webhook_enabled:
        await send_webhook(alert_data)
        channels_sent.append("webhook")
    
    return channels_sent  # ["telegram", "email"]
```

**Tracking**:
```python
alert.channels_sent = ["telegram", "email"]
alert.is_sent = True
alert.sent_at = datetime.utcnow()
```

---

### 9. **System Logging to Database** ✅

**Location**: `app/workers/monitor_task.py`

```python
def log_to_db(db, level, service, message, details=None):
    log = SystemLog(
        level=level,  # INFO, WARNING, ERROR
        service=service,  # monitor_task, price_check, alert_sent
        message=message,
        details=details or {}  # JSON with context
    )
    db.add(log)
    db.commit()
```

**Usage Examples**:
```python
# Price monitoring
log_to_db(db, "INFO", "monitor_task", f"Found {len(routes)} active routes")

# Price check
log_to_db(db, "INFO", "price_check", f"Price recorded", {
    "route_id": 17,
    "price": 147.00,
    "api_source": "amadeus"
})

# Alert sent
log_to_db(db, "INFO", "alert_sent", f"Alert sent", {
    "alert_id": 20,
    "channels": ["telegram", "email"]
})

# Errors
log_to_db(db, "ERROR", "price_check", f"API failed", {
    "route_id": 17,
    "error": str(e)
})
```

**Rollback Safety**:
```python
except Exception as e:
    logger.error(f"Failed to write log: {e}")
    db.rollback()  # Prevents cascading failures
```

---

## 🎯 Real-World Example

### Complete Monitoring Cycle

**1. Route Created** (via API or Frontend):
```json
{
  "origin": "JFK",
  "destination": "LAX",
  "departure_date": "2025-12-15",
  "return_date": "2025-12-22",
  "drop_threshold": 20
}
```

**2. Celery Worker Runs** (every 15 minutes):
```
✅ Query 3 APIs in parallel (Kiwi, Amadeus, Duffel)
   - Amadeus returns: 5 flights, cheapest $147
   - Kiwi returns: 0 flights (API down)
   - Duffel returns: 3 flights, cheapest $152

❌ ALL APIs failed? → Trigger scraper with proxy rotation
   (This case: 2/3 APIs succeeded, so NO scraper)

💾 Save price to database:
   price_history: $147, api_source="amadeus", checked_at=now()
```

**3. Price Analysis**:
```
📊 Calculate baseline (if not exists):
   - Last 30 days average: $198.45
   - Min: $140
   - Max: $250
   - Sample count: 45

📉 Detect drop:
   - Drop from baseline: 25.9% (> 20% threshold!)
   - Drop from recent: 23.1%
   - Confidence: 0.9 (high sample count)

🚨 Create alert:
   - Type: "price_drop" (not error_fare, <40%)
   - Old price: $198.45
   - New price: $147.00
```

**4. Alert Dispatch**:
```
📤 Send to Telegram:
   "🚨 Price Drop! JFK→LAX now $147 (was $198.45). Save 25.9%!"

📧 Send to Email:
   HTML email with flight details + booking link

✅ Update alert record:
   channels_sent = ["telegram", "email"]
   is_sent = true
   sent_at = 2025-11-12 07:43:00
```

**5. System Logging**:
```sql
INSERT INTO system_logs VALUES
  ('INFO', 'price_check', 'Price recorded for route 17', '{"price": 147, "api_source": "amadeus"}'),
  ('INFO', 'alert_created', 'Alert created for route 17', '{"alert_id": 20, "drop": 25.9}'),
  ('INFO', 'alert_sent', 'Alert sent for route 17', '{"channels": ["telegram", "email"]}');
```

---

## 📋 Configuration Summary

### `.env` File Settings

```bash
# Monitoring
MONITOR_INTERVAL_MINUTES=15     # How often to check prices
BASELINE_DAYS=30                # Rolling window for baseline
MIN_DROP_THRESHOLD=15.0         # Default alert threshold
ERROR_FARE_THRESHOLD=40.0       # Mistake fare detection

# Scraper (Fallback)
ENABLE_SCRAPER=true             # Enable scraping when APIs fail
SCRAPER_PROXIES=http://p1:8080,http://p2:8080  # Comma-separated

# APIs
AMADEUS_API_KEY=...
KIWI_API_KEY=...
DUFFEL_API_TOKEN=...

# Alerts
TELEGRAM_BOT_TOKEN=...
SENDGRID_API_KEY=...
WEBHOOK_URL=...
```

---

## 🔍 Monitoring & Debugging

### Query System Logs
```python
# All errors today
logs = db.query(SystemLog).filter(
    SystemLog.level == "ERROR",
    SystemLog.created_at >= today
).all()

# Price check failures
logs = db.query(SystemLog).filter(
    SystemLog.service == "price_check",
    SystemLog.level == "ERROR"
).all()

# Alert delivery tracking
logs = db.query(SystemLog).filter(
    SystemLog.service == "alert_sent"
).order_by(SystemLog.created_at.desc()).limit(10).all()
```

### Check API Sources
```python
# Which API provided the best prices?
records = db.query(PriceHistory).filter(
    PriceHistory.route_id == 17
).all()

for r in records:
    print(f"{r.api_source}: ${r.price}")
# Output:
# amadeus: $147.00
# scraper_google_flights: $152.00
# kiwi: $149.50
```

---

## ✅ Production Ready

All requested features are fully implemented:

✅ **API fallback** - 3 APIs with intelligent aggregation  
✅ **Web scraping** - Only when ALL APIs fail  
✅ **Proxy + retry** - Proxy rotation, exponential backoff  
✅ **Configurable intervals** - Celery Beat + .env config  
✅ **Complete database** - 5 tables with indices  
✅ **Baseline logic** - Rolling 30-day averages  
✅ **Drop detection** - Multiple methods with confidence  
✅ **Error fare flagging** - 40%+ threshold detection  
✅ **System logging** - All events tracked in DB  

**Architecture validated by Architect Agent** ✅  
**All critical issues resolved** ✅  
**Database migrations applied** ✅  
**API running successfully** ✅  

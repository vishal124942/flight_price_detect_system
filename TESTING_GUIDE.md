# Flight Price Monitor - Complete Testing Guide

## 🎯 How to Test the System for Real Working Functionality

This guide shows you how to test every component of the Flight Price Monitor system with real flight data and alerts.

---

## 📋 Prerequisites

Before testing, you need API keys for:

### 1. **Flight Search APIs** (at least one)
- **Kiwi/Tequila API** (Recommended - easiest to get)
  - Sign up: https://tequila.kiwi.com/portal/login
  - Free tier: 100+ requests/month
  - Get API key from dashboard
  
- **Amadeus API** (Optional - more comprehensive)
  - Sign up: https://developers.amadeus.com/register
  - Free tier: 2000 requests/month
  - Get Client ID and Client Secret
  
- **Duffel API** (Optional - newer, good for bookings)
  - Sign up: https://duffel.com/
  - Get API token

### 2. **Alert Channels** (at least one)
- **Telegram Bot** (Recommended - instant alerts)
  - Create bot: Message @BotFather on Telegram
  - Send `/newbot` and follow instructions
  - Get bot token and your chat ID
  
- **Email via SendGrid** (Optional)
  - Sign up: https://sendgrid.com/
  - Get API key
  - Verify sender email
  
- **Webhook** (Optional - for custom integrations)
  - Use webhook.site or your own endpoint

---

## 🐳 Step 1: Set Up Environment Variables

Create a `.env` file in the project root:

```bash
# Database (already configured in Replit)
DATABASE_URL=your_database_url_here

# Redis (for Docker deployment)
REDIS_URL=redis://redis:6379

# Flight API Keys (add at least ONE)
KIWI_API_KEY=your_kiwi_api_key_here
AMADEUS_CLIENT_ID=your_amadeus_client_id_here
AMADEUS_CLIENT_SECRET=your_amadeus_secret_here
DUFFEL_API_TOKEN=your_duffel_token_here

# Alert Channels (add at least ONE)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here
SENDGRID_API_KEY=your_sendgrid_key_here
SENDGRID_FROM_EMAIL=verified@yourdomain.com
WEBHOOK_URL=https://webhook.site/your-unique-url

# Monitoring Configuration
PRICE_CHECK_INTERVAL=300  # Check every 5 minutes (300 seconds)
MIN_DROP_PERCENTAGE=15    # Alert on 15%+ price drops
ERROR_FARE_THRESHOLD=50   # Flag 50%+ drops as error fares
```

**Important**: You don't need ALL API keys. Start with:
- **Minimum**: Kiwi API + Telegram Bot
- **Better**: Kiwi + Amadeus + Telegram + Email

---

## 🚀 Step 2: Deploy with Docker

### Option A: Quick Start (Recommended)

```bash
# Build all services
docker-compose build --no-cache

# Start everything
docker-compose up -d

# Check all services are running
docker-compose ps
```

You should see 6 services running:
- ✅ frontend (Nginx + React)
- ✅ api (FastAPI)
- ✅ worker (Celery worker)
- ✅ beat (Celery scheduler)
- ✅ postgres (Database)
- ✅ redis (Cache/broker)

### Option B: Development Mode (see logs)

```bash
# Run with logs visible
docker-compose up

# Or follow logs for specific service
docker-compose logs -f api
docker-compose logs -f worker
```

---

## 🌐 Step 3: Access the Frontend

Open your browser to: **http://localhost:3000**

You should see:
- ✅ Beautiful purple gradient sidebar
- ✅ Dashboard page
- ✅ Navigation working

---

## 🧪 Step 4: Test Adding a Monitored Route

### Test Case 1: Add a Popular Route

1. **Click "Routes" in the sidebar**
2. **Click "Add New Route" button**
3. **Fill in the form**:
   ```
   Origin: JFK (New York)
   Destination: LAX (Los Angeles)
   Departure Date: [Pick a date 2-4 weeks from now]
   Return Date: [Pick a date 7 days after departure]
   Cabin Class: Economy
   Adults: 1
   Children: 0
   Infants: 0
   Drop Threshold: 15%
   ```
4. **Click "Create Route"**

**Expected Result**:
- ✅ Modal closes
- ✅ New route card appears in the grid
- ✅ Shows "Monitoring" indicator with pulse

### Test Case 2: Add an International Route

Try a route with more price variation:
```
Origin: NYC (or JFK)
Destination: LON (London)
Departure: [3-4 weeks from now]
Return: [10 days later]
Cabin: Economy
Adults: 2
Drop Threshold: 20%
```

---

## 🔍 Step 5: Verify Price Monitoring is Working

### Check Backend Logs

```bash
# Watch the Celery worker logs
docker-compose logs -f worker

# Watch the API logs
docker-compose logs -f api
```

**What to look for**:
```
{"event": "Starting price check for route JFK → LAX", ...}
{"event": "Found price: $245.00 USD from American Airlines", ...}
{"event": "Baseline price stored: $245.00", ...}
{"event": "Checking price against baseline...", ...}
```

### Check Database

```bash
# Connect to the database
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory

db = SessionLocal()
routes = db.query(MonitoredRoute).all()
print(f'Monitored Routes: {len(routes)}')

for route in routes:
    print(f'  {route.origin} → {route.destination}')
    prices = db.query(PriceHistory).filter_by(route_id=route.id).count()
    print(f'    Price checks: {prices}')
"
```

---

## 🔔 Step 6: Test Alert Functionality

### Manual Alert Test

You can trigger a test alert to verify your channels work:

```bash
# Test Telegram alert
docker-compose exec api python -c "
from app.services.alerts import AlertService
from app.models import PriceAlert

alert_service = AlertService()

# Create test alert
test_alert = PriceAlert(
    route_id=1,
    alert_type='price_drop',
    old_price=500.0,
    new_price=350.0,
    drop_percentage=30.0,
    currency='USD',
    airline='American Airlines',
    message='Test Alert: Price dropped 30% from $500 to $350',
    channels_sent=['telegram'],
    is_sent=False
)

# Send via Telegram
result = alert_service.send_telegram_alert(test_alert)
print(f'Telegram alert sent: {result}')
"
```

**Expected Result**:
- ✅ Message appears in your Telegram chat
- ✅ Contains flight details and price info

### Monitor for Real Alerts

The system checks prices every 5 minutes (configurable). To see real alerts:

1. **Wait for initial baseline** (first check)
2. **Wait for price changes** (subsequent checks)
3. **Check the Alerts page** in the frontend

**Go to**: http://localhost:3000/alerts

You should see alerts when:
- Price drops by 15%+ (configurable threshold)
- Error fare detected (50%+ drop from baseline)

---

## 📊 Step 7: Test Dashboard Features

### View Dashboard Statistics

**Go to**: http://localhost:3000/dashboard

**Should display**:
- Total Routes: [Number of routes you added]
- Active Routes: [Same number if all active]
- Total Alerts: [Number of alerts triggered]
- Recent Alerts (24h): [Alerts from last day]

**Recent Alerts Section**:
- Shows last 5 alerts
- Color-coded (blue for price drop, orange for error fare)
- Displays price changes
- "Book Now" buttons (if booking URLs available)

### Test Refresh

1. Click the "Refresh" button
2. Should see spinner animation
3. Data updates with latest from database

---

## 🎯 Step 8: Test Complete Workflow

### End-to-End Test Scenario

**Scenario**: Monitor a flight and receive an alert when price drops

1. **Add Route** (as in Step 4)
   ```
   JFK → LAX
   Departure: 2 weeks from now
   Adults: 1
   Threshold: 15%
   ```

2. **Wait for Initial Check** (5 minutes)
   - Check worker logs: `docker-compose logs -f worker`
   - Should see: "Baseline price stored: $XXX"

3. **Wait for Price Change**
   - Normally happens naturally over hours/days
   - For faster testing, you can manually insert a lower price alert

4. **Verify Alert Sent**
   - Check Telegram/Email
   - Check Alerts page in frontend
   - Verify alert details are correct

5. **Test Booking Link**
   - Click "Book Now" on an alert
   - Should open airline/booking site in new tab

---

## 🔧 Step 9: Advanced Testing

### Test Error Fare Detection

Error fares are rare but valuable. To test:

```bash
# Manually trigger error fare alert
docker-compose exec api python -c "
from app.services.price_analyzer import PriceAnalyzer
from app.models.database import SessionLocal

db = SessionLocal()
analyzer = PriceAnalyzer(db)

# Simulate error fare (70% drop from baseline)
result = analyzer.analyze_price(
    route_id=1,
    current_price=150.0,
    baseline_price=500.0
)

print(f'Is error fare: {result[\"is_error_fare\"]}')
print(f'Should alert: {result[\"should_alert\"]}')
"
```

### Test Multiple Routes

Add 3-5 different routes to test:
- Different origins/destinations
- Different cabin classes
- Different passenger counts
- Different thresholds

### Test Route Deletion

1. Go to Routes page
2. Click delete icon on a route card
3. Confirm deletion
4. Verify route disappears
5. Check that monitoring stops for that route

---

## 📈 Step 10: Monitor System Health

### Check All Services

```bash
# View status of all containers
docker-compose ps

# Check resource usage
docker stats

# View all logs
docker-compose logs --tail=100
```

### API Health Check

```bash
# Check API health endpoint
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "timestamp": "2025-11-06T18:30:00.000Z"
}
```

### Database Check

```bash
# Check database statistics
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory

db = SessionLocal()

print('=== Database Statistics ===')
print(f'Monitored Routes: {db.query(MonitoredRoute).count()}')
print(f'Price Alerts: {db.query(PriceAlert).count()}')
print(f'Price History: {db.query(PriceHistory).count()}')
"
```

---

## 🐛 Troubleshooting

### Frontend Shows "Connection Error"

**Problem**: Frontend can't reach API

**Solution**:
```bash
# Check if API is running
docker-compose ps api

# Check API logs
docker-compose logs api

# Restart API
docker-compose restart api
```

### No Alerts Being Sent

**Problem**: Price checks running but no alerts

**Possible causes**:
1. **No significant price changes yet** - Wait longer or check different routes
2. **API keys invalid** - Verify in `.env` file
3. **Threshold too high** - Lower the drop_threshold (try 10%)
4. **Celery worker not running** - Check: `docker-compose ps worker`

**Debug**:
```bash
# Check worker logs
docker-compose logs worker | grep "price"

# Check if Telegram credentials work
docker-compose exec api python -c "
import os
print(f'Bot Token: {os.getenv(\"TELEGRAM_BOT_TOKEN\")[:10]}...')
print(f'Chat ID: {os.getenv(\"TELEGRAM_CHAT_ID\")}')
"
```

### Flight API Not Returning Results

**Problem**: No prices found for routes

**Solution**:
- Try popular routes (NYC-LAX, NYC-LON, SFO-NYC)
- Check dates are 2+ weeks in future
- Verify API key is valid
- Check API logs for errors

### Worker Not Processing Tasks

**Problem**: Celery beat/worker not running

**Solution**:
```bash
# Restart worker and beat
docker-compose restart worker beat

# Check Redis is running
docker-compose ps redis

# View beat schedule
docker-compose logs beat | grep "schedule"
```

---

## ✅ Testing Checklist

Use this to verify everything works:

### Frontend
- [ ] Dashboard loads and shows correct stats
- [ ] Routes page displays monitored routes
- [ ] Add Route modal opens and form works
- [ ] Route deletion works
- [ ] Alerts page shows alerts with filtering
- [ ] Navigation between pages works
- [ ] Responsive design on mobile/tablet
- [ ] Refresh buttons work on all pages

### Backend API
- [ ] Health endpoint responds (`/health`)
- [ ] Dashboard stats endpoint works (`/dashboard/stats`)
- [ ] Can create route (`POST /routes`)
- [ ] Can list routes (`GET /routes`)
- [ ] Can delete route (`DELETE /routes/{id}`)
- [ ] Can list alerts (`GET /alerts`)

### Price Monitoring
- [ ] Celery worker is running
- [ ] Celery beat scheduling tasks
- [ ] Price checks happening every 5 minutes
- [ ] Baseline prices being stored
- [ ] Price history being recorded
- [ ] Price comparisons working

### Alerts
- [ ] Telegram alerts sending (if configured)
- [ ] Email alerts sending (if configured)
- [ ] Webhook alerts sending (if configured)
- [ ] Alert details are accurate
- [ ] Booking URLs work
- [ ] Alert history visible in frontend

### Database
- [ ] Routes being stored
- [ ] Price history being recorded
- [ ] Alerts being saved
- [ ] Data persists after restart

---

## 🎯 Quick Test Script

Run this for a quick end-to-end test:

```bash
#!/bin/bash

echo "🚀 Flight Price Monitor - Quick Test"
echo "===================================="

echo "1. Checking services..."
docker-compose ps

echo -e "\n2. Testing API health..."
curl -s http://localhost:8000/health | jq .

echo -e "\n3. Testing frontend..."
curl -s http://localhost:3000 | grep -q "FlightWatch" && echo "✅ Frontend running" || echo "❌ Frontend error"

echo -e "\n4. Checking database..."
docker-compose exec -T api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute
db = SessionLocal()
count = db.query(MonitoredRoute).count()
print(f'✅ Database connected - {count} routes monitored')
"

echo -e "\n5. Checking worker..."
docker-compose logs --tail=5 worker | grep -q "celery" && echo "✅ Worker running" || echo "❌ Worker error"

echo -e "\n✅ Quick test complete!"
echo "Visit http://localhost:3000 to use the app"
```

---

## 📚 Next Steps After Testing

Once everything is working:

1. **Monitor real routes** - Add routes you actually care about
2. **Adjust thresholds** - Fine-tune drop_threshold based on results
3. **Set up production** - Deploy to a cloud provider
4. **Add more routes** - Monitor 5-10 routes for best results
5. **Check alerts daily** - Review the Alerts page regularly

---

## 💡 Tips for Best Results

### Route Selection
- ✅ **Popular routes** get more accurate pricing
- ✅ **Flexible dates** (2-4 weeks out) show more variation
- ✅ **International routes** have bigger price swings
- ❌ Avoid routes with very few flights

### Threshold Tuning
- **15-20%** - Good for regular monitoring
- **25-30%** - Only significant drops
- **10-15%** - More alerts, some false positives

### API Selection
- **Kiwi** - Best for budget flights, easy to use
- **Amadeus** - Most comprehensive, more complex
- **Duffel** - Good for bookings, newer platform

### Alert Channels
- **Telegram** - Instant, no spam filters
- **Email** - Professional, may delay
- **Webhook** - For custom integrations

---

## 🎉 You're Ready!

The system is now fully tested and ready to monitor flight prices. You should be seeing:

✅ Routes being monitored automatically  
✅ Prices being checked every 5 minutes  
✅ Alerts when prices drop significantly  
✅ Beautiful frontend showing all data  
✅ Complete alert history  

**Happy price hunting!** ✈️💰

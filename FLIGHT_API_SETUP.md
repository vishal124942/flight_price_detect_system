# 🛫 Flight API Setup Guide - Amadeus & Duffel

Complete guide to get API keys and test flight price checking with Amadeus and Duffel APIs.

---

## 🎯 Choose Your Flight API

Your system supports **3 flight APIs**:

1. **Kiwi/Tequila** - Good coverage, easy to use
2. **Amadeus** ⭐ - Best for comprehensive flight data (RECOMMENDED)
3. **Duffel** - Modern API, great for bookings

You can use **one or all three**! The system automatically aggregates results from all configured APIs.

---

## 🚀 Option 1: Amadeus API (Recommended)

### **Why Amadeus?**
✅ Official GDS (Global Distribution System)  
✅ Comprehensive flight data from 400+ airlines  
✅ **FREE tier** with 2,000 API calls/month  
✅ Best for price comparison and monitoring  
✅ OAuth authentication (secure)  

---

### **Step 1: Create Amadeus Account**

1. Go to: **https://developers.amadeus.com/**
2. Click **"Register"** or **"Sign Up"**
3. Fill in your details:
   - Email address
   - Password
   - First & Last name
   - Company name (can be "Personal" or anything)
4. **Verify your email** (check inbox)
5. Log in to Amadeus for Developers dashboard

---

### **Step 2: Create an App**

1. Once logged in, click **"My Apps"** or **"Create New App"**
2. Fill in:
   - **App Name**: `Flight Price Monitor` (or anything)
   - **Description**: `Personal flight price monitoring system`
3. Click **"Create"**
4. You'll see your app dashboard

---

### **Step 3: Get API Credentials**

On your app dashboard, you'll see:

1. **API Key** (Client ID) - Copy this
2. **API Secret** (Client Secret) - Copy this

**IMPORTANT**: Switch to **"Self-Service"** plan for free tier:
- Click on **"Self-Service"** tab
- This gives you **2,000 free API calls/month**

---

### **Step 4: Add to `.env`**

```bash
# Amadeus API (for flight price checking)
AMADEUS_API_KEY=YourApiKeyHere123
AMADEUS_API_SECRET=YourApiSecretHere456
```

---

### **Step 5: Test Amadeus API**

```bash
# Restart Docker to load credentials
docker-compose restart

# Test Amadeus API
docker-compose exec api python -c "
import asyncio
from app.services.flight_apis import AmadeusAPI
from datetime import datetime, timedelta

async def test():
    api = AmadeusAPI()
    
    # Test authentication first
    token = await api.get_access_token()
    if token:
        print('✅ Amadeus authentication successful!')
        print(f'Access Token: {token[:20]}...')
    else:
        print('❌ Amadeus authentication failed')
        return
    
    # Search for flights
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print('\nSearching for flights: JFK → LAX')
    print(f'Departure: {departure.strftime(\"%Y-%m-%d\")}')
    print(f'Return: {return_date.strftime(\"%Y-%m-%d\")}')
    
    flights = await api.search_flights(
        origin='JFK',
        destination='LAX',
        departure_date=departure,
        return_date=return_date,
        adults=1,
        cabin_class='economy'
    )
    
    if flights:
        print(f'\n✅ Found {len(flights)} flights!')
        for i, flight in enumerate(flights[:3], 1):
            print(f'\n  Flight {i}:')
            print(f'    💰 Price: {flight[\"price\"]} {flight[\"currency\"]}')
            print(f'    ✈️  Airline: {flight[\"airline\"]}')
            print(f'    🔢 Flight #: {flight.get(\"flight_number\", \"N/A\")}')
    else:
        print('\n❌ No flights found')
    
    await api.close()

asyncio.run(test())
"
```

**Expected Output**:
```
✅ Amadeus authentication successful!
Access Token: eyJhbGciOiJIUzI1NiI...

Searching for flights: JFK → LAX
Departure: 2025-11-26
Return: 2025-12-03

✅ Found 5 flights!

  Flight 1:
    💰 Price: 298.50 USD
    ✈️  Airline: AA
    🔢 Flight #: 123

  Flight 2:
    💰 Price: 325.00 USD
    ✈️  Airline: DL
    🔢 Flight #: 456
```

---

## 🎯 Option 2: Duffel API

### **Why Duffel?**
✅ Modern, developer-friendly API  
✅ **FREE sandbox** for testing  
✅ Clean JSON responses  
✅ Great for bookings and holds  
✅ 400+ airlines  

---

### **Step 1: Create Duffel Account**

1. Go to: **https://duffel.com/**
2. Click **"Sign Up"** or **"Get Started"**
3. Fill in your details:
   - Email
   - Password
   - Company name (can be "Personal")
4. **Verify your email**
5. Log in to Duffel dashboard

---

### **Step 2: Get API Token**

1. In the Duffel dashboard, go to **"Settings"** or **"API Keys"**
2. You'll see two environments:
   - **Test Mode** (sandbox) - FREE, unlimited for testing
   - **Live Mode** - Real bookings (requires approval)
3. **Copy your Test API Token** (starts with `duffel_test_`)

---

### **Step 3: Add to `.env`**

```bash
# Duffel API (for flight price checking)
DUFFEL_API_TOKEN=duffel_test_YourTokenHere123456789
```

---

### **Step 4: Test Duffel API**

```bash
# Restart Docker
docker-compose restart

# Test Duffel API
docker-compose exec api python -c "
import asyncio
from app.services.flight_apis import DuffelAPI
from datetime import datetime, timedelta

async def test():
    api = DuffelAPI()
    
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print('🔍 Searching Duffel API: JFK → LAX')
    print(f'Departure: {departure.strftime(\"%Y-%m-%d\")}')
    print(f'Return: {return_date.strftime(\"%Y-%m-%d\")}')
    print('(This may take 5-10 seconds...)')
    
    flights = await api.search_flights(
        origin='JFK',
        destination='LAX',
        departure_date=departure,
        return_date=return_date,
        adults=1,
        cabin_class='economy'
    )
    
    if flights:
        print(f'\n✅ Found {len(flights)} flights!')
        for i, flight in enumerate(flights[:3], 1):
            print(f'\n  Flight {i}:')
            print(f'    💰 Price: {flight[\"price\"]} {flight[\"currency\"]}')
            print(f'    ✈️  Airline: {flight[\"airline\"]}')
            print(f'    🔢 Flight #: {flight.get(\"flight_number\", \"N/A\")}')
    else:
        print('\n❌ No flights found')
    
    await api.close()

asyncio.run(test())
"
```

---

## 🌟 Option 3: Use ALL APIs (Recommended!)

Your system can use **all three APIs** simultaneously and show you the **best prices** from each!

### **Complete `.env` with All APIs**

```bash
# ============================================
# DATABASE & REDIS
# ============================================
DATABASE_URL=postgresql://neondb_owner:npg_bMsu9Ly3aWpt@ep-autumn-art-ahxw4cn0.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require
REDIS_URL=redis://redis:6379

# ============================================
# TELEGRAM & EMAIL ALERTS
# ============================================
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
SENDGRID_API_KEY=SG.your_key_here
SENDGRID_FROM_EMAIL=your-email@example.com
SENDGRID_TO_EMAIL=your-email@example.com

# ============================================
# FLIGHT APIs (Choose one or use all!)
# ============================================

# Kiwi/Tequila API
KIWI_API_KEY=your_kiwi_key_here

# Amadeus API (recommended)
AMADEUS_API_KEY=YourAmadeusApiKeyHere
AMADEUS_API_SECRET=YourAmadeusSecretHere

# Duffel API
DUFFEL_API_TOKEN=duffel_test_YourTokenHere

# ============================================
# MONITORING SETTINGS
# ============================================
PRICE_CHECK_INTERVAL=300  # Check every 5 minutes
MIN_DROP_PERCENTAGE=15
ERROR_FARE_THRESHOLD=50
```

---

### **Test All APIs Together**

```bash
docker-compose restart

docker-compose exec api python -c "
import asyncio
from app.services.flight_apis import FlightAPIAggregator
from datetime import datetime, timedelta

async def test():
    aggregator = FlightAPIAggregator()
    
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print('🔍 Searching ALL Flight APIs: JFK → LAX')
    print(f'Departure: {departure.strftime(\"%Y-%m-%d\")}')
    print(f'Return: {return_date.strftime(\"%Y-%m-%d\")}')
    print('\nQuerying Kiwi, Amadeus, and Duffel...\n')
    
    flights = await aggregator.search_all(
        origin='JFK',
        destination='LAX',
        departure_date=departure,
        return_date=return_date,
        adults=1,
        cabin_class='economy'
    )
    
    if flights:
        print(f'✅ Found {len(flights)} total flights from all APIs!\n')
        print('TOP 5 CHEAPEST FLIGHTS:')
        print('=' * 60)
        
        for i, flight in enumerate(flights[:5], 1):
            source = flight['api_source'].upper()
            print(f'\n{i}. [{source}] {flight[\"price\"]} {flight[\"currency\"]}')
            print(f'   Airline: {flight.get(\"airline\", \"N/A\")}')
            if flight.get('flight_number'):
                print(f'   Flight #: {flight[\"flight_number\"]}')
    else:
        print('❌ No flights found from any API')
    
    await aggregator.close_all()

asyncio.run(test())
"
```

**Expected Output**:
```
🔍 Searching ALL Flight APIs: JFK → LAX
Departure: 2025-11-26
Return: 2025-12-03

Querying Kiwi, Amadeus, and Duffel...

✅ Found 15 total flights from all APIs!

TOP 5 CHEAPEST FLIGHTS:
============================================================

1. [KIWI] 289.00 USD
   Airline: American Airlines
   Flight #: 123

2. [AMADEUS] 298.50 USD
   Airline: AA
   Flight #: 456

3. [DUFFEL] 305.00 USD
   Airline: DL
   Flight #: 789

4. [AMADEUS] 312.00 USD
   Airline: UA
   Flight #: 234

5. [KIWI] 325.00 USD
   Airline: Delta
   Flight #: 567
```

🎉 **Now you're comparing prices from ALL APIs!**

---

## 🧪 Test with a Real Route

Add a route via the frontend or API, then monitor it:

```bash
# 1. Add demo data
docker-compose exec api python scripts/populate_demo_data.py

# 2. Manually trigger price check for route #1
docker-compose exec api python -c "
import asyncio
from app.workers.tasks import monitor_route

asyncio.run(monitor_route(route_id=1))
"

# 3. Check if price was recorded
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import PriceHistory

db = SessionLocal()
history = db.query(PriceHistory).order_by(PriceHistory.checked_at.desc()).first()

if history:
    print(f'✅ Latest price check:')
    print(f'   Price: {history.price} {history.currency}')
    print(f'   Airline: {history.airline}')
    print(f'   API Source: {history.api_source}')
    print(f'   Checked: {history.checked_at}')
else:
    print('❌ No price history found')
"
```

---

## 📊 API Comparison

| Feature | Kiwi/Tequila | Amadeus | Duffel |
|---------|--------------|---------|--------|
| **Free Tier** | Limited | 2,000 calls/month | Unlimited sandbox |
| **Airlines** | 800+ | 400+ | 400+ |
| **Setup** | Easiest | Medium | Easy |
| **Booking Links** | ✅ Yes | ❌ No | ✅ Yes |
| **Best For** | Quick prices | Comprehensive data | Modern bookings |
| **Response Time** | Fast (1-2s) | Medium (2-4s) | Slower (5-10s) |

---

## 🚦 Quick Setup Summary

### **Minimal Setup (Choose One)**

**Option A: Amadeus Only**
```bash
AMADEUS_API_KEY=your_key
AMADEUS_API_SECRET=your_secret
```

**Option B: Duffel Only**
```bash
DUFFEL_API_TOKEN=duffel_test_your_token
```

**Option C: All APIs** (Best!)
```bash
KIWI_API_KEY=your_kiwi_key
AMADEUS_API_KEY=your_amadeus_key
AMADEUS_API_SECRET=your_amadeus_secret
DUFFEL_API_TOKEN=duffel_test_your_token
```

---

## 🔍 Troubleshooting

### **Amadeus Issues**

**❌ "Authentication failed"**
```bash
# Check credentials
docker-compose exec api python -c "
import os
print('API Key:', os.getenv('AMADEUS_API_KEY', 'NOT SET'))
print('Secret:', os.getenv('AMADEUS_API_SECRET', 'NOT SET'))
"
```

**Fix**: Make sure you're using **Self-Service** credentials, not test mode

---

### **Duffel Issues**

**❌ "Unauthorized"**
```bash
# Check token
docker-compose exec api python -c "
import os
token = os.getenv('DUFFEL_API_TOKEN', 'NOT SET')
print('Token:', token[:20] + '...' if token != 'NOT SET' else 'NOT SET')
"
```

**Fix**: Make sure token starts with `duffel_test_` for sandbox

---

### **No Results from Any API**

**Possible reasons**:
1. Airport codes incorrect (use IATA codes: JFK, LAX, not city names)
2. Dates too far in the future (try 14-30 days out)
3. Invalid cabin class (use: economy, premium_economy, business, first)
4. API rate limits reached

---

## 🎯 Next Steps

Once APIs are working:

1. **Enable automatic monitoring**:
   ```bash
   # Celery worker will check prices every 5 minutes
   docker-compose logs -f worker
   ```

2. **View in frontend**:
   - Go to: http://localhost:3000
   - Add routes
   - See price history and alerts

3. **Get real alerts**:
   - Make sure Telegram + Email are configured
   - Price drops will trigger notifications!

---

## 📚 API Documentation

- **Amadeus**: https://developers.amadeus.com/self-service/category/flights
- **Duffel**: https://duffel.com/docs/api
- **Kiwi**: https://tequila.kiwi.com/portal/docs

---

## ✅ Success Checklist

- [ ] Created Amadeus account
- [ ] Got Amadeus API key + secret
- [ ] Created Duffel account (optional)
- [ ] Got Duffel test token (optional)
- [ ] Added credentials to `.env`
- [ ] Restarted Docker: `docker-compose restart`
- [ ] Tested individual APIs successfully
- [ ] Tested aggregator (all APIs together)
- [ ] Saw real flight prices returned
- [ ] Ready to monitor routes!

---

**You're ready to search real flights!** ✈️💰

Now combine with Telegram/Email alerts and you have a complete flight price monitoring system! 🚀

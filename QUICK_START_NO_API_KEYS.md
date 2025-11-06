# ⚡ Quick Start - No API Keys Needed!

Test the complete Flight Price Monitor system in **3 simple steps** without any external API keys.

---

## Step 1: Minimal Setup (30 seconds)

Create `.env` file:

```bash
DATABASE_URL=postgresql://neondb_owner:npg_bMsu9Ly3aWpt@ep-autumn-art-ahxw4cn0.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require
REDIS_URL=redis://redis:6379
```

That's it! No flight APIs, no Telegram, no email needed.

---

## Step 2: Start Docker (1 minute)

```bash
docker-compose up -d
```

---

## Step 3: Add Demo Data (1 minute)

```bash
docker-compose exec api python scripts/populate_demo_data.py
```

**What this does**:
- Creates 7 monitored routes (JFK→LAX, SFO→JFK, etc.)
- Generates 100+ price history records
- Creates 20+ price alerts (drops and error fares)

---

## 🎉 That's It! Open Your Browser

Go to: **http://localhost:3000**

### What You'll See:

**Dashboard** (`/dashboard`):
- Total Routes: 7
- Active Routes: 7
- Total Alerts: ~20
- Recent Alerts: Beautiful cards showing price drops

**Routes** (`/routes`):
- Grid of 7 route cards
- Origin → Destination
- Departure/return dates
- Monitoring indicators
- Try adding a new route!
- Try deleting a route!

**Alerts** (`/alerts`):
- ~20 price alerts
- Filter by: All | Price Drops | Error Fares
- Color-coded cards
- "Book Now" buttons
- Price comparisons

---

## 🧪 Test Features

### Add a New Route
1. Go to Routes page
2. Click "Add New Route"
3. Fill form: `ATL → DFW`, future dates, 1 adult
4. Submit
5. New card appears! ✨

### Delete a Route
1. Click trash icon on any route
2. Confirm
3. Route disappears! ✨

### Filter Alerts
1. Go to Alerts page
2. Click "Price Drops" filter
3. Click "Error Fares" filter
4. See filtering work! ✨

---

## 📊 View the Data

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert

db = SessionLocal()
print(f'Routes: {db.query(MonitoredRoute).count()}')
print(f'Alerts: {db.query(PriceAlert).count()}')

print('\nRecent Alerts:')
for alert in db.query(PriceAlert).order_by(PriceAlert.created_at.desc()).limit(5):
    print(f'  • {alert.message}')
"
```

---

## 🔄 Start Fresh

Want to reset and try again?

```bash
# Clear all data
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory

db = SessionLocal()
db.query(PriceAlert).delete()
db.query(PriceHistory).delete()
db.query(MonitoredRoute).delete()
db.commit()
print('✅ Cleared!')
"

# Add demo data again
docker-compose exec api python scripts/populate_demo_data.py
```

---

## ✅ What Works Without API Keys

✅ Beautiful frontend with gradients  
✅ All 3 pages (Dashboard, Routes, Alerts)  
✅ Add/delete routes  
✅ View price alerts  
✅ Filter alerts  
✅ See statistics  
✅ Responsive design  
✅ Smooth animations  
✅ Database storage  
✅ Complete UI testing  

---

## ❌ What Requires API Keys

❌ Automatic price monitoring (Celery worker)  
❌ Real flight price lookups  
❌ Live alert notifications (Telegram/Email)  
❌ Actual booking links  

**But you can test everything else!** The demo data shows exactly how it will work with real APIs.

---

## 🚀 When Ready for Production

1. Get Kiwi API key: https://tequila.kiwi.com/portal/login
2. Get Telegram bot: Message @BotFather on Telegram
3. Add to `.env`:
   ```bash
   KIWI_API_KEY=your_key_here
   TELEGRAM_BOT_TOKEN=your_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   ```
4. Restart: `docker-compose restart`
5. Clear demo data and add real routes!

---

## 📚 More Details

- **Full testing guide**: See `DEMO_MODE_TESTING.md`
- **Complete docs**: See `TESTING_GUIDE.md`
- **API reference**: See `docs/API_DOCUMENTATION.md`

---

**You're testing without API keys!** 🎉

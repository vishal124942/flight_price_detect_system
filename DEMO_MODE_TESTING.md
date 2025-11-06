# Demo Mode Testing - No API Keys Required!

## 🎯 Test the Complete System Without Flight API Keys

This guide shows you how to test **every feature** of the Flight Price Monitor using demo data - no external API keys needed!

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Minimal Environment Setup

Create a `.env` file with just the database:

```bash
# Database (copy from Replit environment)
DATABASE_URL=postgresql://neondb_owner:npg_bMsu9Ly3aWpt@ep-autumn-art-ahxw4cn0.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require

# Redis
REDIS_URL=redis://redis:6379

# Demo Mode (no API keys needed!)
DEMO_MODE=true

# Monitoring (optional - adjust as needed)
PRICE_CHECK_INTERVAL=60  # Check every minute for demo
MIN_DROP_PERCENTAGE=15
ERROR_FARE_THRESHOLD=50
```

**That's it!** No flight API keys, no Telegram, no email needed for demo mode.

---

### Step 2: Start Docker Services

```bash
# Build everything
docker-compose build --no-cache

# Start all services
docker-compose up -d

# Check they're running
docker-compose ps
```

---

### Step 3: Open Frontend

Go to: **http://localhost:3000**

You'll see the beautiful interface! 🎨

---

## 📊 Demo Data Setup Scripts

I'll create several Python scripts you can run to populate the system with realistic demo data.

### Script 1: Add Demo Routes

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute
from datetime import datetime, timedelta

db = SessionLocal()

# Create demo routes
demo_routes = [
    {
        'origin': 'JFK',
        'destination': 'LAX',
        'departure_date': datetime.now() + timedelta(days=14),
        'return_date': datetime.now() + timedelta(days=21),
        'cabin_class': 'economy',
        'adults': 1,
        'children': 0,
        'infants': 0,
        'drop_threshold': 15.0,
        'is_active': True
    },
    {
        'origin': 'SFO',
        'destination': 'JFK',
        'departure_date': datetime.now() + timedelta(days=10),
        'return_date': datetime.now() + timedelta(days=17),
        'cabin_class': 'business',
        'adults': 2,
        'children': 1,
        'infants': 0,
        'drop_threshold': 20.0,
        'is_active': True
    },
    {
        'origin': 'ORD',
        'destination': 'MIA',
        'departure_date': datetime.now() + timedelta(days=30),
        'return_date': datetime.now() + timedelta(days=37),
        'cabin_class': 'economy',
        'adults': 1,
        'children': 0,
        'infants': 0,
        'drop_threshold': 15.0,
        'is_active': True
    },
    {
        'origin': 'LAX',
        'destination': 'LHR',
        'departure_date': datetime.now() + timedelta(days=45),
        'return_date': datetime.now() + timedelta(days=60),
        'cabin_class': 'premium_economy',
        'adults': 2,
        'children': 0,
        'infants': 0,
        'drop_threshold': 25.0,
        'is_active': True
    },
    {
        'origin': 'BOS',
        'destination': 'SEA',
        'departure_date': datetime.now() + timedelta(days=20),
        'return_date': None,  # One-way
        'cabin_class': 'economy',
        'adults': 1,
        'children': 0,
        'infants': 0,
        'drop_threshold': 10.0,
        'is_active': True
    }
]

for route_data in demo_routes:
    route = MonitoredRoute(**route_data)
    db.add(route)

db.commit()
print(f'✅ Created {len(demo_routes)} demo routes!')

# Display them
routes = db.query(MonitoredRoute).all()
for r in routes:
    print(f'  📍 {r.origin} → {r.destination} ({r.cabin_class})')
"
```

**Now refresh your frontend Routes page** - you'll see 5 beautiful route cards! ✨

---

### Script 2: Add Demo Price History

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceHistory
from datetime import datetime, timedelta
import random

db = SessionLocal()
routes = db.query(MonitoredRoute).all()

# Create realistic price history for each route
for route in routes:
    # Base prices by route type
    base_prices = {
        ('JFK', 'LAX'): 250,
        ('SFO', 'JFK'): 280,
        ('ORD', 'MIA'): 180,
        ('LAX', 'LHR'): 650,
        ('BOS', 'SEA'): 220
    }
    
    base_price = base_prices.get((route.origin, route.destination), 300)
    
    # Adjust for cabin class
    if route.cabin_class == 'business':
        base_price *= 3
    elif route.cabin_class == 'premium_economy':
        base_price *= 1.5
    elif route.cabin_class == 'first':
        base_price *= 5
    
    # Create 10 price points over last 5 days
    for i in range(10):
        days_ago = 5 - (i * 0.5)
        price_variation = random.uniform(0.85, 1.15)  # ±15% variation
        price = base_price * price_variation
        
        history = PriceHistory(
            route_id=route.id,
            price=round(price, 2),
            currency='USD',
            airline=random.choice(['American Airlines', 'Delta', 'United', 'Southwest', 'JetBlue']),
            booking_url=f'https://example.com/book/{route.id}',
            checked_at=datetime.now() - timedelta(days=days_ago)
        )
        db.add(history)

db.commit()
count = db.query(PriceHistory).count()
print(f'✅ Created {count} demo price history entries!')
"
```

---

### Script 3: Add Demo Price Alerts

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert
from datetime import datetime, timedelta
import random

db = SessionLocal()
routes = db.query(MonitoredRoute).all()

alerts_created = 0

for route in routes:
    # Create 2-3 alerts per route
    num_alerts = random.randint(2, 3)
    
    for i in range(num_alerts):
        # Some price drops, some error fares
        is_error_fare = random.random() < 0.3  # 30% chance
        
        if is_error_fare:
            old_price = random.uniform(400, 800)
            new_price = old_price * random.uniform(0.3, 0.5)  # 50-70% drop
            alert_type = 'error_fare'
            drop_pct = None
        else:
            old_price = random.uniform(200, 600)
            drop_pct = random.uniform(15, 40)
            new_price = old_price * (1 - drop_pct/100)
            alert_type = 'price_drop'
        
        message = f'{"🔥 Error fare detected" if is_error_fare else "📉 Price drop"}: '
        message += f'{route.origin} → {route.destination} '
        if old_price:
            message += f'from \${old_price:.0f} to \${new_price:.0f}'
            if drop_pct:
                message += f' ({drop_pct:.0f}% off)'
        
        alert = PriceAlert(
            route_id=route.id,
            alert_type=alert_type,
            old_price=round(old_price, 2) if old_price else None,
            new_price=round(new_price, 2),
            drop_percentage=round(drop_pct, 1) if drop_pct else None,
            currency='USD',
            airline=random.choice(['American', 'Delta', 'United', 'Southwest', 'JetBlue', 'Alaska']),
            booking_url=f'https://www.google.com/flights?hl=en#flt={route.origin}.{route.destination}',
            message=message,
            channels_sent=['email', 'telegram'],
            is_sent=True,
            created_at=datetime.now() - timedelta(hours=random.randint(1, 72))
        )
        db.add(alert)
        alerts_created += 1

db.commit()
print(f'✅ Created {alerts_created} demo price alerts!')
"
```

---

## 🎨 See It All Working!

After running those scripts, **refresh your frontend**:

### Dashboard (`/dashboard`)
You'll see:
- **Total Routes**: 5
- **Active Routes**: 5
- **Total Alerts**: ~12-15
- **Recent Alerts**: Last 5 alerts displayed with beautiful cards

### Routes Page (`/routes`)
You'll see:
- 5 route cards in a beautiful grid
- Each showing origin → destination
- Cabin class, passenger count
- "Monitoring" pulse indicator
- Delete buttons

### Alerts Page (`/alerts`)
You'll see:
- Stats showing total alerts, price drops, error fares
- Filter buttons working
- All alerts in chronological order
- Color-coded (blue for price drops, orange for error fares)
- "Book Now" buttons (open in new tab)

---

## 🧪 Interactive Testing

### Test 1: Add a New Route via Frontend

1. Go to **Routes** page
2. Click **"Add New Route"**
3. Fill the form:
   ```
   Origin: ATL
   Destination: DFW
   Departure: [Pick a future date]
   Return: [Pick a return date]
   Cabin: Economy
   Adults: 1
   ```
4. Click **"Create Route"**

**Result**: New route card appears! ✅

---

### Test 2: Delete a Route

1. On **Routes** page
2. Click the **trash icon** on any route
3. Confirm deletion

**Result**: Route disappears! ✅

---

### Test 3: Filter Alerts

1. Go to **Alerts** page
2. Click **"Price Drops"** filter
3. Click **"Error Fares"** filter
4. Click **"All"** to see everything

**Result**: Filtering works perfectly! ✅

---

### Test 4: Manually Trigger a New Alert

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import PriceAlert
from datetime import datetime

db = SessionLocal()

# Create a fresh alert
alert = PriceAlert(
    route_id=1,  # First route
    alert_type='price_drop',
    old_price=450.00,
    new_price=299.00,
    drop_percentage=33.6,
    currency='USD',
    airline='United Airlines',
    booking_url='https://www.google.com/flights',
    message='🎉 HUGE DROP: JFK → LAX fell 34% from \$450 to \$299!',
    channels_sent=['demo'],
    is_sent=True,
    created_at=datetime.now()
)

db.add(alert)
db.commit()
print('✅ New alert created! Refresh the Alerts page.')
"
```

**Go to Alerts page and refresh** - you'll see your new alert at the top! 🎉

---

## 📊 View All Data

### Check What's in the Database

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory

db = SessionLocal()

print('📊 Database Statistics')
print('=' * 40)
print(f'Monitored Routes: {db.query(MonitoredRoute).count()}')
print(f'Price Alerts: {db.query(PriceAlert).count()}')
print(f'Price History: {db.query(PriceHistory).count()}')
print()

print('📍 Routes:')
for route in db.query(MonitoredRoute).all():
    print(f'  • {route.origin} → {route.destination} ({route.cabin_class})')
print()

print('🔔 Recent Alerts:')
for alert in db.query(PriceAlert).order_by(PriceAlert.created_at.desc()).limit(5):
    print(f'  • {alert.alert_type}: \${alert.new_price} on route #{alert.route_id}')
"
```

---

## 🎯 Complete Testing Workflow

### Full Demo Testing Sequence (10 minutes)

```bash
# 1. Start services
docker-compose up -d

# 2. Add demo routes
docker-compose exec api python -c "
# [Copy Script 1 from above - Add Demo Routes]
"

# 3. Add price history
docker-compose exec api python -c "
# [Copy Script 2 from above - Add Demo Price History]
"

# 4. Add demo alerts
docker-compose exec api python -c "
# [Copy Script 3 from above - Add Demo Price Alerts]
"

# 5. Open browser
open http://localhost:3000

# 6. Test all pages:
#    - Dashboard: See stats and recent alerts
#    - Routes: View all routes, add new one, delete one
#    - Alerts: View all alerts, test filters

# 7. Check logs
docker-compose logs api | tail -20
docker-compose logs frontend | tail -20
```

---

## 🔄 Reset and Start Fresh

Want to clear everything and start over?

```bash
# Clear all data
docker-compose exec api python -c "
from app.models.database import SessionLocal, Base, engine
from app.models import MonitoredRoute, PriceAlert, PriceHistory

db = SessionLocal()

# Delete all data
db.query(PriceAlert).delete()
db.query(PriceHistory).delete()
db.query(MonitoredRoute).delete()
db.commit()

print('✅ All demo data cleared!')
print('Run the demo scripts again to repopulate.')
"
```

Then run the 3 demo scripts again!

---

## 🎨 Screenshot-Worthy Demos

### Demo 1: Dashboard with Rich Data

```bash
# Create 10 routes
# Create 50+ price points
# Create 20+ alerts
# Result: Beautiful, populated dashboard
```

### Demo 2: Error Fare Alert

```bash
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import PriceAlert
from datetime import datetime

db = SessionLocal()

alert = PriceAlert(
    route_id=1,
    alert_type='error_fare',
    old_price=None,
    new_price=89.00,
    drop_percentage=None,
    currency='USD',
    airline='American Airlines',
    booking_url='https://www.google.com/flights',
    message='🔥🔥🔥 ERROR FARE ALERT: NYC → London for only \$89! (Usually \$600+)',
    channels_sent=['telegram', 'email'],
    is_sent=True,
    created_at=datetime.now()
)

db.add(alert)
db.commit()
print('✅ Error fare alert created!')
"
```

---

## 💡 Pro Tips for Demo Mode

### Make It Look Real

1. **Vary cabin classes** - Mix economy, business, first
2. **Use real airport codes** - JFK, LAX, LHR, CDG, etc.
3. **Realistic prices**:
   - Domestic economy: $150-400
   - Domestic business: $500-1200
   - International economy: $400-900
   - International business: $2000-5000
4. **Varied dates** - 2 weeks to 3 months out
5. **Different passenger counts** - 1-4 adults, 0-2 children

### Test Edge Cases

```bash
# One-way flight (no return date)
# Large family (4 adults, 3 children)
# First class international (high price)
# Error fare (crazy low price)
# Multiple alerts for same route
```

---

## 🚀 What You Can Demonstrate

With this demo setup, you can show:

✅ **Frontend Features**:
- Beautiful gradient design
- Responsive layout
- Smooth animations
- All 3 pages working
- Navigation
- Forms and modals
- Filtering and sorting
- Loading states
- Error handling

✅ **Backend Features**:
- Database storage
- Data relationships
- API endpoints
- CRUD operations
- Price history tracking
- Alert generation
- Multiple routes

✅ **Business Logic**:
- Price monitoring concept
- Drop threshold detection
- Error fare identification
- Alert prioritization
- Route management

---

## 🎉 You're Testing Without API Keys!

Now you can:

1. ✅ **Populate the database** with realistic demo data
2. ✅ **Test all frontend features** with real-looking data
3. ✅ **Demonstrate the system** to clients/stakeholders
4. ✅ **Verify everything works** before getting API keys
5. ✅ **Take screenshots** for documentation
6. ✅ **Practice using the interface** 

**No API keys needed!** 🎊

---

## 📝 Next Steps

When you're ready for production:

1. Get flight API keys (Kiwi, Amadeus, or Duffel)
2. Get alert channel credentials (Telegram or SendGrid)
3. Update `.env` with real keys
4. Remove demo data: `DELETE FROM price_alerts; DELETE FROM price_history; DELETE FROM monitored_routes;`
5. Start monitoring real flights!

---

## 🆘 Quick Reference

```bash
# Start everything
docker-compose up -d

# Add demo routes
docker-compose exec api python -c "[Script 1]"

# Add price history
docker-compose exec api python -c "[Script 2]"

# Add alerts
docker-compose exec api python -c "[Script 3]"

# View data
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute
db = SessionLocal()
print(f'Routes: {db.query(MonitoredRoute).count()}')
"

# Clear all data
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory
db = SessionLocal()
db.query(PriceAlert).delete()
db.query(PriceHistory).delete()
db.query(MonitoredRoute).delete()
db.commit()
"

# Restart services
docker-compose restart

# View logs
docker-compose logs -f api
docker-compose logs -f frontend
```

Happy testing! 🚀

# Test Telegram & Email Alerts Only
## No Flight APIs Required!

This guide helps you test **only the alert channels** (Telegram and Email) without needing flight API keys.

---

## 🤖 Step 1: Set Up Telegram Bot (5 minutes - FREE)

### Create Your Bot

1. **Open Telegram** on your phone or computer
2. **Search for**: `@BotFather`
3. **Start a chat** and send: `/newbot`
4. **Follow the prompts**:
   - Bot name: "Flight Price Alerts" (or anything you like)
   - Username: something ending in "bot" (e.g., `my_flight_alerts_bot`)
5. **Copy the bot token** - looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`

### Get Your Chat ID

1. **Search for**: `@userinfobot` in Telegram
2. **Start a chat** and send: `/start`
3. **Copy your chat ID** - looks like: `123456789`

### Test Your Bot

1. **Search for your bot** by the username you created
2. **Start a chat** with it and send: `/start`
3. **Keep this chat open** - alerts will appear here!

---

## 📧 Step 2: Set Up Email Alerts (5 minutes - FREE)

### Option A: SendGrid (Recommended)

1. **Sign up**: https://sendgrid.com/free/
   - Free tier: 100 emails/day forever
2. **Verify your email address** (check your inbox)
3. **Create API Key**:
   - Go to Settings → API Keys
   - Click "Create API Key"
   - Name: "Flight Alerts"
   - Permissions: "Full Access"
   - Copy the key (starts with `SG.`)
4. **Verify sender email**:
   - Go to Settings → Sender Authentication
   - Click "Single Sender Verification"
   - Add your email and verify it

### Option B: Resend (Alternative)

1. **Sign up**: https://resend.com/
   - Free tier: 3,000 emails/month
2. **Get API Key** from dashboard
3. **Verify your domain** or use resend's test domain

---

## ⚙️ Step 3: Configure Environment (2 minutes)

Update your `.env` file:

```bash
# Database (already have this)
DATABASE_URL=postgresql://neondb_owner:npg_bMsu9Ly3aWpt@ep-autumn-art-ahxw4cn0.c-3.us-east-1.aws.neon.tech/neondb?sslmode=require
REDIS_URL=redis://redis:6379

# ===== TELEGRAM ALERTS =====
TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=123456789

# ===== EMAIL ALERTS (SendGrid) =====
SENDGRID_API_KEY=SG.xxxxxxxxxxxxxxxxxxxxxxxx
SENDGRID_FROM_EMAIL=your-verified-email@example.com
SENDGRID_TO_EMAIL=your-email@example.com

# No flight API keys needed!
```

**Important**: Replace with YOUR actual values!

---

## 🚀 Step 4: Restart Docker (1 minute)

```bash
# Rebuild to pick up new environment variables
docker-compose down
docker-compose up -d

# Check services are running
docker-compose ps
```

---

## 🧪 Step 5: Test Telegram Alerts

Run this command to send a test Telegram alert:

```bash
docker-compose exec api python -c "
import os
from app.services.alerts import AlertService
from app.models import PriceAlert

# Create test alert
alert = PriceAlert(
    route_id=1,
    alert_type='price_drop',
    old_price=450.00,
    new_price=299.00,
    drop_percentage=33.6,
    currency='USD',
    airline='United Airlines',
    booking_url='https://www.google.com/flights',
    message='🎉 TEST ALERT: JFK → LAX price dropped 34% from \$450 to \$299!',
    channels_sent=['telegram'],
    is_sent=False
)

# Send alert
service = AlertService()
result = service.send_telegram_alert(alert)

if result:
    print('✅ Telegram alert sent successfully!')
    print(f'   Bot Token: {os.getenv(\"TELEGRAM_BOT_TOKEN\")[:20]}...')
    print(f'   Chat ID: {os.getenv(\"TELEGRAM_CHAT_ID\")}')
    print('   CHECK YOUR TELEGRAM APP NOW! 📱')
else:
    print('❌ Failed to send Telegram alert')
    print('   Check your bot token and chat ID')
"
```

**Check your Telegram** - you should see a beautiful alert message! 📱

---

## 📧 Step 6: Test Email Alerts

Run this command to send a test email alert:

```bash
docker-compose exec api python -c "
import os
from app.services.alerts import AlertService
from app.models import PriceAlert

# Create test alert
alert = PriceAlert(
    route_id=1,
    alert_type='error_fare',
    old_price=800.00,
    new_price=199.00,
    drop_percentage=75.1,
    currency='USD',
    airline='American Airlines',
    booking_url='https://www.google.com/flights',
    message='🔥🔥🔥 ERROR FARE: NYC → London for only \$199! (Usually \$800)',
    channels_sent=['email'],
    is_sent=False
)

# Send alert
service = AlertService()
result = service.send_email_alert(alert)

if result:
    print('✅ Email alert sent successfully!')
    print(f'   From: {os.getenv(\"SENDGRID_FROM_EMAIL\")}')
    print(f'   To: {os.getenv(\"SENDGRID_TO_EMAIL\")}')
    print('   CHECK YOUR EMAIL INBOX NOW! 📧')
else:
    print('❌ Failed to send email alert')
    print('   Check your SendGrid API key and email addresses')
"
```

**Check your email inbox** - you should see a price alert email! 📧

---

## 🎯 Step 7: Test Both Channels Together

Send an alert through BOTH Telegram and Email:

```bash
docker-compose exec api python -c "
from app.services.alerts import AlertService
from app.models import PriceAlert

# Create a big alert
alert = PriceAlert(
    route_id=1,
    alert_type='error_fare',
    old_price=1200.00,
    new_price=299.00,
    drop_percentage=75.1,
    currency='USD',
    airline='Delta',
    booking_url='https://www.google.com/flights',
    message='🚨 AMAZING DEAL: San Francisco → Paris for \$299! (Usually \$1,200 - Save \$901!)',
    channels_sent=['telegram', 'email'],
    is_sent=False
)

# Send via both channels
service = AlertService()

print('Sending alerts...')
telegram_result = service.send_telegram_alert(alert)
email_result = service.send_email_alert(alert)

print(f'\n✅ Telegram: {\"Sent!\" if telegram_result else \"Failed\"}')
print(f'✅ Email: {\"Sent!\" if email_result else \"Failed\"}')
print('\nCheck both Telegram and Email now! 🎉')
"
```

---

## 🔍 Troubleshooting

### Telegram Not Working?

**Check your credentials**:
```bash
docker-compose exec api python -c "
import os
print('Bot Token:', os.getenv('TELEGRAM_BOT_TOKEN')[:20] + '...' if os.getenv('TELEGRAM_BOT_TOKEN') else 'NOT SET')
print('Chat ID:', os.getenv('TELEGRAM_CHAT_ID') or 'NOT SET')
"
```

**Common issues**:
- ❌ Bot token is wrong → Get new one from @BotFather
- ❌ Chat ID is wrong → Get it from @userinfobot
- ❌ Didn't start chat with bot → Search for your bot and send /start
- ❌ .env not loaded → Restart Docker: `docker-compose restart`

### Email Not Working?

**Check your credentials**:
```bash
docker-compose exec api python -c "
import os
print('API Key:', os.getenv('SENDGRID_API_KEY')[:15] + '...' if os.getenv('SENDGRID_API_KEY') else 'NOT SET')
print('From:', os.getenv('SENDGRID_FROM_EMAIL') or 'NOT SET')
print('To:', os.getenv('SENDGRID_TO_EMAIL') or 'NOT SET')
"
```

**Common issues**:
- ❌ API key is wrong → Create new one in SendGrid dashboard
- ❌ From email not verified → Verify in SendGrid settings
- ❌ Email in spam → Check spam folder
- ❌ .env not loaded → Restart Docker: `docker-compose restart`

---

## 📊 View Alert Logs

Check if alerts are being processed:

```bash
# View API logs
docker-compose logs api | grep -i "alert"

# View worker logs
docker-compose logs worker | grep -i "alert"
```

---

## 🎨 Add Demo Data + Test Alerts

Combine demo data with alert testing:

```bash
# 1. Add demo data
docker-compose exec api python scripts/populate_demo_data.py

# 2. Open frontend
# Go to: http://localhost:3000

# 3. Send test alerts for the demo routes
docker-compose exec api python -c "
from app.models.database import SessionLocal
from app.models import MonitoredRoute
from app.services.alerts import AlertService
from app.models import PriceAlert
from datetime import datetime

db = SessionLocal()
routes = db.query(MonitoredRoute).limit(3).all()

service = AlertService()

for route in routes:
    alert = PriceAlert(
        route_id=route.id,
        alert_type='price_drop',
        old_price=500.00,
        new_price=349.00,
        drop_percentage=30.2,
        currency='USD',
        airline='Delta',
        booking_url=f'https://www.google.com/flights?hl=en#flt={route.origin}.{route.destination}',
        message=f'📉 Price Alert: {route.origin} → {route.destination} dropped 30% to \$349!',
        channels_sent=['telegram', 'email'],
        is_sent=False,
        created_at=datetime.now()
    )
    
    # Send alerts
    telegram_result = service.send_telegram_alert(alert)
    email_result = service.send_email_alert(alert)
    
    # Save to database
    alert.is_sent = True
    db.add(alert)
    db.commit()
    
    print(f'Alert sent for {route.origin} → {route.destination}')

print(f'\n✅ Sent alerts for {len(routes)} routes!')
print('Check Telegram and Email!')
"
```

---

## ✅ What You Can Test

With Telegram and Email configured:

✅ **Telegram notifications** - Instant alerts  
✅ **Email notifications** - Professional alerts  
✅ **Multi-channel alerts** - Send to both  
✅ **Alert formatting** - See how alerts look  
✅ **Database storage** - Alerts saved in DB  
✅ **Frontend display** - Alerts show in UI  

---

## 🎉 Success Checklist

- [ ] Telegram bot created and token copied
- [ ] Chat ID obtained and tested
- [ ] SendGrid account created and API key copied
- [ ] Sender email verified
- [ ] `.env` file updated with all credentials
- [ ] Docker restarted to load new env vars
- [ ] Test Telegram alert received ✅
- [ ] Test email alert received ✅
- [ ] Both channels working together ✅
- [ ] Alerts visible in frontend `/alerts` page ✅

---

## 💡 Next Steps

Once alerts are working:

1. **Add demo routes**: `docker-compose exec api python scripts/populate_demo_data.py`
2. **Send multiple test alerts** for different scenarios
3. **View in frontend**: http://localhost:3000/alerts
4. **Later**: Add flight API keys to enable automatic monitoring

---

## 🚀 Quick Reference

```bash
# Test Telegram
docker-compose exec api python -c "
from app.services.alerts import AlertService
from app.models import PriceAlert
alert = PriceAlert(message='Test Telegram Alert', route_id=1, alert_type='price_drop', new_price=299.0)
print('Sent!' if AlertService().send_telegram_alert(alert) else 'Failed')
"

# Test Email
docker-compose exec api python -c "
from app.services.alerts import AlertService
from app.models import PriceAlert
alert = PriceAlert(message='Test Email Alert', route_id=1, alert_type='price_drop', new_price=299.0)
print('Sent!' if AlertService().send_email_alert(alert) else 'Failed')
"

# Restart Docker
docker-compose restart

# View logs
docker-compose logs api | grep -i alert
```

---

**You're ready to test alerts!** 🎉📱📧

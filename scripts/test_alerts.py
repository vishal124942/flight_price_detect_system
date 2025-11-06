"""
Test Alert Channels (Telegram & Email)
No flight API keys needed!
"""

import os
from app.services.alerts import AlertService
from app.models import PriceAlert
from datetime import datetime


def test_telegram():
    """Test Telegram alert"""
    print("\n🤖 Testing Telegram Alert...")
    print("=" * 50)
    
    # Check credentials
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if not bot_token or not chat_id:
        print("❌ Telegram credentials not found!")
        print("   Add to .env file:")
        print("   TELEGRAM_BOT_TOKEN=your_token_here")
        print("   TELEGRAM_CHAT_ID=your_chat_id_here")
        return False
    
    print(f"Bot Token: {bot_token[:20]}...")
    print(f"Chat ID: {chat_id}")
    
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
        message='🎉 TEST ALERT: JFK → LAX price dropped 34% from $450 to $299!',
        channels_sent=['telegram'],
        is_sent=False,
        created_at=datetime.now()
    )
    
    # Send alert
    service = AlertService()
    result = service.send_telegram_alert(alert)
    
    if result:
        print("\n✅ SUCCESS! Telegram alert sent!")
        print("   📱 Check your Telegram app now!")
        return True
    else:
        print("\n❌ FAILED to send Telegram alert")
        print("   Check your credentials and try again")
        return False


def test_email():
    """Test Email alert"""
    print("\n📧 Testing Email Alert...")
    print("=" * 50)
    
    # Check credentials
    api_key = os.getenv('SENDGRID_API_KEY')
    from_email = os.getenv('SENDGRID_FROM_EMAIL')
    to_email = os.getenv('SENDGRID_TO_EMAIL')
    
    if not api_key or not from_email:
        print("❌ Email credentials not found!")
        print("   Add to .env file:")
        print("   SENDGRID_API_KEY=your_key_here")
        print("   SENDGRID_FROM_EMAIL=verified@example.com")
        print("   SENDGRID_TO_EMAIL=your@email.com")
        return False
    
    print(f"API Key: {api_key[:15]}...")
    print(f"From: {from_email}")
    print(f"To: {to_email or from_email}")
    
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
        message='🔥🔥🔥 ERROR FARE: NYC → London for only $199! (Usually $800)',
        channels_sent=['email'],
        is_sent=False,
        created_at=datetime.now()
    )
    
    # Send alert
    service = AlertService()
    result = service.send_email_alert(alert)
    
    if result:
        print("\n✅ SUCCESS! Email alert sent!")
        print("   📧 Check your email inbox now!")
        print("   (Check spam folder if not in inbox)")
        return True
    else:
        print("\n❌ FAILED to send email alert")
        print("   Check your credentials and try again")
        return False


def test_both_channels():
    """Test both Telegram and Email together"""
    print("\n🚀 Testing BOTH Channels...")
    print("=" * 50)
    
    # Create a special alert
    alert = PriceAlert(
        route_id=1,
        alert_type='error_fare',
        old_price=1200.00,
        new_price=299.00,
        drop_percentage=75.1,
        currency='USD',
        airline='Delta',
        booking_url='https://www.google.com/flights',
        message='🚨 AMAZING DEAL: San Francisco → Paris for $299! (Usually $1,200 - Save $901!)',
        channels_sent=['telegram', 'email'],
        is_sent=False,
        created_at=datetime.now()
    )
    
    # Send via both channels
    service = AlertService()
    
    print("Sending to Telegram...")
    telegram_result = service.send_telegram_alert(alert)
    
    print("Sending to Email...")
    email_result = service.send_email_alert(alert)
    
    print("\n" + "=" * 50)
    print("📊 Results:")
    print(f"   Telegram: {'✅ Sent!' if telegram_result else '❌ Failed'}")
    print(f"   Email: {'✅ Sent!' if email_result else '❌ Failed'}")
    
    if telegram_result or email_result:
        print("\n🎉 At least one channel working!")
        print("   Check your Telegram and Email now!")
        return True
    else:
        print("\n❌ Both channels failed")
        print("   Check your credentials")
        return False


def main():
    """Main test function"""
    print("\n" + "="*50)
    print("🧪 ALERT CHANNELS TEST")
    print("="*50)
    print("\nThis will test your Telegram and Email alerts")
    print("Make sure you've added credentials to .env file")
    
    # Ask what to test
    print("\nWhat would you like to test?")
    print("1. Telegram only")
    print("2. Email only")
    print("3. Both channels")
    print("4. Quick test (both)")
    
    try:
        choice = input("\nEnter choice (1-4) or press Enter for 4: ").strip()
        if not choice:
            choice = "4"
    except EOFError:
        # Running non-interactively, test both
        choice = "4"
    
    if choice == "1":
        test_telegram()
    elif choice == "2":
        test_email()
    elif choice == "3" or choice == "4":
        test_both_channels()
    else:
        print("Invalid choice, testing both channels...")
        test_both_channels()
    
    print("\n" + "="*50)
    print("✅ Test Complete!")
    print("="*50)


if __name__ == "__main__":
    main()

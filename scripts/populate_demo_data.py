"""
Populate Demo Data for Flight Price Monitor
No API keys required - creates realistic demo data for testing
"""

from app.models.database import SessionLocal
from app.models import MonitoredRoute, PriceAlert, PriceHistory
from datetime import datetime, timedelta
import random


def clear_all_data(db):
    """Clear all existing demo data"""
    print("🗑️  Clearing existing data...")
    db.query(PriceAlert).delete()
    db.query(PriceHistory).delete()
    db.query(MonitoredRoute).delete()
    db.commit()
    print("✅ All data cleared!")


def create_demo_routes(db):
    """Create realistic monitored routes"""
    print("\n📍 Creating demo routes...")
    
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
        },
        {
            'origin': 'ATL',
            'destination': 'DEN',
            'departure_date': datetime.now() + timedelta(days=25),
            'return_date': datetime.now() + timedelta(days=32),
            'cabin_class': 'economy',
            'adults': 3,
            'children': 2,
            'infants': 1,
            'drop_threshold': 18.0,
            'is_active': True
        },
        {
            'origin': 'MIA',
            'destination': 'CDG',
            'departure_date': datetime.now() + timedelta(days=60),
            'return_date': datetime.now() + timedelta(days=75),
            'cabin_class': 'business',
            'adults': 2,
            'children': 0,
            'infants': 0,
            'drop_threshold': 30.0,
            'is_active': True
        }
    ]

    for route_data in demo_routes:
        route = MonitoredRoute(**route_data)
        db.add(route)

    db.commit()
    print(f"✅ Created {len(demo_routes)} demo routes!")
    
    # Display them
    for r in db.query(MonitoredRoute).all():
        return_info = f"→ {r.return_date.strftime('%b %d')}" if r.return_date else "(one-way)"
        print(f"   • {r.origin} → {r.destination} | {r.departure_date.strftime('%b %d')} {return_info} | {r.cabin_class} | {r.adults} adult(s)")


def create_price_history(db):
    """Create realistic price history for each route"""
    print("\n💰 Creating price history...")
    
    routes = db.query(MonitoredRoute).all()
    total_prices = 0
    
    # Base prices by route
    base_prices = {
        ('JFK', 'LAX'): 250,
        ('SFO', 'JFK'): 280,
        ('ORD', 'MIA'): 180,
        ('LAX', 'LHR'): 650,
        ('BOS', 'SEA'): 220,
        ('ATL', 'DEN'): 200,
        ('MIA', 'CDG'): 700
    }
    
    airlines = ['American Airlines', 'Delta', 'United', 'Southwest', 'JetBlue', 'Alaska Airlines', 'Spirit']
    
    for route in routes:
        base_price = base_prices.get((route.origin, route.destination), 300)
        
        # Adjust for cabin class
        if route.cabin_class == 'business':
            base_price *= 3
        elif route.cabin_class == 'premium_economy':
            base_price *= 1.5
        elif route.cabin_class == 'first':
            base_price *= 5
        
        # Adjust for passengers
        base_price *= route.adults
        if route.children:
            base_price += (route.children * base_price * 0.75)
        
        # Create 15 price points over last 7 days
        for i in range(15):
            days_ago = 7 - (i * 0.5)
            price_variation = random.uniform(0.85, 1.15)  # ±15% variation
            price = base_price * price_variation
            
            history = PriceHistory(
                route_id=route.id,
                price=round(price, 2),
                currency='USD',
                airline=random.choice(airlines),
                booking_url=f'https://www.google.com/flights?hl=en#flt={route.origin}.{route.destination}',
                api_source='demo',
                checked_at=datetime.now() - timedelta(days=days_ago)
            )
            db.add(history)
            total_prices += 1

    db.commit()
    print(f"✅ Created {total_prices} price history entries!")


def create_price_alerts(db):
    """Create realistic price drop and error fare alerts"""
    print("\n🔔 Creating price alerts...")
    
    routes = db.query(MonitoredRoute).all()
    alerts_created = 0
    
    airlines = ['American', 'Delta', 'United', 'Southwest', 'JetBlue', 'Alaska', 'Spirit', 'Frontier']

    for route in routes:
        # Create 2-4 alerts per route
        num_alerts = random.randint(2, 4)
        
        for i in range(num_alerts):
            # 30% chance of error fare
            is_error_fare = random.random() < 0.3
            
            if is_error_fare:
                old_price = random.uniform(400, 1000)
                new_price = old_price * random.uniform(0.25, 0.45)  # 55-75% drop
                alert_type = 'error_fare'
                drop_pct = ((old_price - new_price) / old_price) * 100
                
                message = f'🔥🔥🔥 ERROR FARE: {route.origin} → {route.destination} '
                message += f'dropped {drop_pct:.0f}% to ${new_price:.0f}! '
                message += f'(Usually ${old_price:.0f})'
            else:
                old_price = random.uniform(250, 800)
                drop_pct = random.uniform(16, 45)  # 16-45% drop
                new_price = old_price * (1 - drop_pct/100)
                alert_type = 'price_drop'
                
                message = f'📉 Price Drop: {route.origin} → {route.destination} '
                message += f'fell {drop_pct:.0f}% from ${old_price:.0f} to ${new_price:.0f}'
            
            alert = PriceAlert(
                route_id=route.id,
                alert_type=alert_type,
                old_price=round(old_price, 2),
                new_price=round(new_price, 2),
                drop_percentage=round(drop_pct, 1),
                currency='USD',
                airline=random.choice(airlines),
                booking_url=f'https://www.google.com/flights?hl=en#flt={route.origin}.{route.destination}',
                message=message,
                channels_sent=['email', 'telegram'] if is_error_fare else ['email'],
                is_sent=True,
                created_at=datetime.now() - timedelta(hours=random.randint(1, 168))  # Last 7 days
            )
            db.add(alert)
            alerts_created += 1

    db.commit()
    print(f"✅ Created {alerts_created} price alerts!")
    
    # Show breakdown
    error_fares = db.query(PriceAlert).filter(PriceAlert.alert_type == 'error_fare').count()
    price_drops = db.query(PriceAlert).filter(PriceAlert.alert_type == 'price_drop').count()
    print(f"   • Error fares: {error_fares}")
    print(f"   • Price drops: {price_drops}")


def display_summary(db):
    """Display summary of created data"""
    print("\n" + "="*50)
    print("📊 DEMO DATA SUMMARY")
    print("="*50)
    
    total_routes = db.query(MonitoredRoute).count()
    active_routes = db.query(MonitoredRoute).filter(MonitoredRoute.is_active == True).count()
    total_alerts = db.query(PriceAlert).count()
    total_history = db.query(PriceHistory).count()
    
    print(f"Monitored Routes: {total_routes}")
    print(f"Active Routes: {active_routes}")
    print(f"Price Alerts: {total_alerts}")
    print(f"Price History Records: {total_history}")
    
    print("\n" + "="*50)
    print("🎉 Demo data ready!")
    print("="*50)
    print("\n📱 Open your browser to: http://localhost:3000")
    print("   • Dashboard: See stats and recent alerts")
    print("   • Routes: View and manage monitored routes")
    print("   • Alerts: Browse all price drops and error fares")
    print("\n✨ No API keys needed - everything is working!")


def main():
    """Main function to populate all demo data"""
    print("\n🚀 Flight Price Monitor - Demo Data Generator")
    print("="*50)
    
    db = SessionLocal()
    
    try:
        # Option to clear existing data
        existing_routes = db.query(MonitoredRoute).count()
        if existing_routes > 0:
            print(f"\n⚠️  Found {existing_routes} existing routes.")
            response = input("Clear existing data? (y/n): ").lower()
            if response == 'y':
                clear_all_data(db)
        
        # Create all demo data
        create_demo_routes(db)
        create_price_history(db)
        create_price_alerts(db)
        
        # Show summary
        display_summary(db)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    main()

"""
Test Flight APIs (Kiwi, Amadeus, Duffel)
Simple script to test flight price checking
"""

import asyncio
import os
from app.services.flight_apis import KiwiAPI, AmadeusAPI, DuffelAPI, FlightAPIAggregator
from datetime import datetime, timedelta


async def test_kiwi():
    """Test Kiwi/Tequila API"""
    print("\n" + "="*60)
    print("🥝 Testing Kiwi/Tequila API")
    print("="*60)
    
    api_key = os.getenv('KIWI_API_KEY')
    if not api_key:
        print("❌ KIWI_API_KEY not set in .env")
        print("   Sign up: https://tequila.kiwi.com/portal/login")
        return False
    
    print(f"API Key: {api_key[:15]}...")
    
    api = KiwiAPI()
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print(f"\n🔍 Searching: JFK → LAX")
    print(f"   Departure: {departure.strftime('%Y-%m-%d')}")
    print(f"   Return: {return_date.strftime('%Y-%m-%d')}")
    
    try:
        flights = await api.search_flights(
            origin='JFK',
            destination='LAX',
            departure_date=departure,
            return_date=return_date,
            adults=1,
            cabin_class='economy'
        )
        
        if flights:
            print(f"\n✅ SUCCESS! Found {len(flights)} flights")
            print("\nTop 3 Results:")
            for i, flight in enumerate(flights[:3], 1):
                print(f"\n  {i}. ${flight['price']} {flight['currency']}")
                print(f"     Airline: {flight.get('airline', 'N/A')}")
                print(f"     Flight #: {flight.get('flight_number', 'N/A')}")
                if flight.get('booking_url'):
                    print(f"     Book: {flight['booking_url'][:50]}...")
            await api.close()
            return True
        else:
            print("\n⚠️  No flights found (may be API issue or invalid route)")
            await api.close()
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        await api.close()
        return False


async def test_amadeus():
    """Test Amadeus API"""
    print("\n" + "="*60)
    print("🎫 Testing Amadeus API")
    print("="*60)
    
    api_key = os.getenv('AMADEUS_API_KEY')
    api_secret = os.getenv('AMADEUS_API_SECRET')
    
    if not api_key or not api_secret:
        print("❌ Amadeus credentials not set in .env")
        print("   Add: AMADEUS_API_KEY and AMADEUS_API_SECRET")
        print("   Sign up: https://developers.amadeus.com/")
        return False
    
    print(f"API Key: {api_key[:15]}...")
    print(f"Secret: {api_secret[:15]}...")
    
    api = AmadeusAPI()
    
    # Test authentication first
    print("\n🔐 Authenticating...")
    token = await api.get_access_token()
    
    if not token:
        print("❌ Authentication failed!")
        print("   Check your API key and secret")
        await api.close()
        return False
    
    print(f"✅ Authentication successful!")
    print(f"   Access Token: {token[:20]}...")
    
    # Search flights
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print(f"\n🔍 Searching: JFK → LAX")
    print(f"   Departure: {departure.strftime('%Y-%m-%d')}")
    print(f"   Return: {return_date.strftime('%Y-%m-%d')}")
    
    try:
        flights = await api.search_flights(
            origin='JFK',
            destination='LAX',
            departure_date=departure,
            return_date=return_date,
            adults=1,
            cabin_class='economy'
        )
        
        if flights:
            print(f"\n✅ SUCCESS! Found {len(flights)} flights")
            print("\nTop 3 Results:")
            for i, flight in enumerate(flights[:3], 1):
                print(f"\n  {i}. ${flight['price']} {flight['currency']}")
                print(f"     Airline: {flight.get('airline', 'N/A')}")
                print(f"     Flight #: {flight.get('flight_number', 'N/A')}")
            await api.close()
            return True
        else:
            print("\n⚠️  No flights found")
            await api.close()
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        await api.close()
        return False


async def test_duffel():
    """Test Duffel API"""
    print("\n" + "="*60)
    print("✈️  Testing Duffel API")
    print("="*60)
    
    api_token = os.getenv('DUFFEL_API_TOKEN')
    
    if not api_token:
        print("❌ DUFFEL_API_TOKEN not set in .env")
        print("   Sign up: https://duffel.com/")
        print("   Use test token (duffel_test_...)")
        return False
    
    print(f"API Token: {api_token[:20]}...")
    
    api = DuffelAPI()
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print(f"\n🔍 Searching: JFK → LAX")
    print(f"   Departure: {departure.strftime('%Y-%m-%d')}")
    print(f"   Return: {return_date.strftime('%Y-%m-%d')}")
    print("   (Duffel can take 5-10 seconds...)")
    
    try:
        flights = await api.search_flights(
            origin='JFK',
            destination='LAX',
            departure_date=departure,
            return_date=return_date,
            adults=1,
            cabin_class='economy'
        )
        
        if flights:
            print(f"\n✅ SUCCESS! Found {len(flights)} flights")
            print("\nTop 3 Results:")
            for i, flight in enumerate(flights[:3], 1):
                print(f"\n  {i}. ${flight['price']} {flight['currency']}")
                print(f"     Airline: {flight.get('airline', 'N/A')}")
                print(f"     Flight #: {flight.get('flight_number', 'N/A')}")
            await api.close()
            return True
        else:
            print("\n⚠️  No flights found")
            await api.close()
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        await api.close()
        return False


async def test_all_apis():
    """Test all APIs together using aggregator"""
    print("\n" + "="*60)
    print("🌟 Testing ALL APIs (Aggregator)")
    print("="*60)
    
    # Check which APIs are configured
    has_kiwi = bool(os.getenv('KIWI_API_KEY'))
    has_amadeus = bool(os.getenv('AMADEUS_API_KEY') and os.getenv('AMADEUS_API_SECRET'))
    has_duffel = bool(os.getenv('DUFFEL_API_TOKEN'))
    
    print("\nConfigured APIs:")
    print(f"  {'✅' if has_kiwi else '❌'} Kiwi/Tequila")
    print(f"  {'✅' if has_amadeus else '❌'} Amadeus")
    print(f"  {'✅' if has_duffel else '❌'} Duffel")
    
    if not (has_kiwi or has_amadeus or has_duffel):
        print("\n❌ No flight APIs configured!")
        print("   Add at least one API to .env file")
        return False
    
    aggregator = FlightAPIAggregator()
    departure = datetime.now() + timedelta(days=14)
    return_date = datetime.now() + timedelta(days=21)
    
    print(f"\n🔍 Searching ALL APIs: JFK → LAX")
    print(f"   Departure: {departure.strftime('%Y-%m-%d')}")
    print(f"   Return: {return_date.strftime('%Y-%m-%d')}")
    print("\n   Querying all configured APIs...")
    
    try:
        flights = await aggregator.search_all(
            origin='JFK',
            destination='LAX',
            departure_date=departure,
            return_date=return_date,
            adults=1,
            cabin_class='economy'
        )
        
        if flights:
            print(f"\n✅ SUCCESS! Found {len(flights)} total flights")
            
            # Group by API
            by_api = {}
            for flight in flights:
                api = flight['api_source']
                by_api[api] = by_api.get(api, 0) + 1
            
            print("\nResults by API:")
            for api, count in by_api.items():
                print(f"  • {api.upper()}: {count} flights")
            
            print("\n🏆 TOP 5 CHEAPEST FLIGHTS:")
            print("="*60)
            for i, flight in enumerate(flights[:5], 1):
                source = flight['api_source'].upper()
                print(f"\n{i}. [{source}] ${flight['price']} {flight['currency']}")
                print(f"   Airline: {flight.get('airline', 'N/A')}")
                if flight.get('flight_number'):
                    print(f"   Flight #: {flight['flight_number']}")
            
            await aggregator.close_all()
            return True
        else:
            print("\n⚠️  No flights found from any API")
            await aggregator.close_all()
            return False
            
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")
        await aggregator.close_all()
        return False


async def main():
    """Main test function"""
    print("\n" + "="*60)
    print("🧪 FLIGHT API TESTING TOOL")
    print("="*60)
    
    print("\nWhat would you like to test?")
    print("1. Kiwi/Tequila only")
    print("2. Amadeus only")
    print("3. Duffel only")
    print("4. All APIs (aggregated)")
    print("5. Test each individually, then aggregated")
    
    try:
        choice = input("\nEnter choice (1-5) or press Enter for 4: ").strip()
        if not choice:
            choice = "4"
    except EOFError:
        # Running non-interactively
        choice = "4"
    
    results = {}
    
    if choice == "1":
        results['kiwi'] = await test_kiwi()
    elif choice == "2":
        results['amadeus'] = await test_amadeus()
    elif choice == "3":
        results['duffel'] = await test_duffel()
    elif choice == "4":
        results['all'] = await test_all_apis()
    elif choice == "5":
        results['kiwi'] = await test_kiwi()
        results['amadeus'] = await test_amadeus()
        results['duffel'] = await test_duffel()
        results['all'] = await test_all_apis()
    else:
        print("\nInvalid choice, testing all APIs...")
        results['all'] = await test_all_apis()
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for api, success in results.items():
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{api.upper()}: {status}")
    
    print("\n" + "="*60)
    print("✅ Testing Complete!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(main())

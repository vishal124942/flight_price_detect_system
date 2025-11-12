import httpx
from typing import List, Dict, Optional, Any
from datetime import datetime
from app.config import settings
import structlog
import asyncio

logger = structlog.get_logger()


class FlightAPIBase:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        raise NotImplementedError
    
    async def close(self):
        await self.client.aclose()


class KiwiAPI(FlightAPIBase):
    BASE_URL = "https://api.tequila.kiwi.com"
    
    def __init__(self):
        super().__init__()
        self.api_key = settings.KIWI_API_KEY
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        if not self.api_key:
            logger.warning("Kiwi API key not configured")
            return []
        
        try:
            headers = {"apikey": self.api_key}
            params = {
                "fly_from": origin,
                "fly_to": destination,
                "date_from": departure_date.strftime("%d/%m/%Y"),
                "date_to": departure_date.strftime("%d/%m/%Y"),
                "adults": adults,
                "curr": "USD",
                "limit": 5
            }
            
            if return_date:
                params["return_from"] = return_date.strftime("%d/%m/%Y")
                params["return_to"] = return_date.strftime("%d/%m/%Y")
            
            response = await self.client.get(
                f"{self.BASE_URL}/v2/search",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            results = []
            for flight in data.get("data", []):
                results.append({
                    "price": flight.get("price"),
                    "currency": flight.get("currency", "USD"),
                    "airline": flight["route"][0].get("airline") if flight.get("route") else None,
                    "flight_number": flight["route"][0].get("flight_no") if flight.get("route") else None,
                    "booking_url": flight.get("deep_link"),
                    "api_source": "kiwi",
                    "raw_data": flight
                })
            
            logger.info(f"Kiwi API returned {len(results)} flights", origin=origin, destination=destination)
            return results
            
        except Exception as e:
            logger.error(f"Kiwi API error: {str(e)}")
            return []


class AmadeusAPI(FlightAPIBase):
    BASE_URL = "https://test.api.amadeus.com"
    
    def __init__(self):
        super().__init__()
        self.api_key = settings.AMADEUS_API_KEY
        self.api_secret = settings.AMADEUS_API_SECRET
        self.access_token = None
    
    async def get_access_token(self):
        if not self.api_key or not self.api_secret:
            return None
        
        try:
            response = await self.client.post(
                f"{self.BASE_URL}/v1/security/oauth2/token",
                data={
                    "grant_type": "client_credentials",
                    "client_id": self.api_key,
                    "client_secret": self.api_secret
                }
            )
            response.raise_for_status()
            self.access_token = response.json().get("access_token")
            return self.access_token
        except Exception as e:
            logger.error(f"Amadeus auth error: {str(e)}")
            return None
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        if not self.api_key or not self.api_secret:
            logger.warning("Amadeus API credentials not configured")
            return []
        
        if not self.access_token:
            await self.get_access_token()
        
        if not self.access_token:
            return []
        
        try:
            headers = {"Authorization": f"Bearer {self.access_token}"}
            params = {
                "originLocationCode": origin,
                "destinationLocationCode": destination,
                "departureDate": departure_date.strftime("%Y-%m-%d"),
                "adults": adults,
                "currencyCode": "USD",
                "max": 5
            }
            
            if return_date:
                params["returnDate"] = return_date.strftime("%Y-%m-%d")
            
            response = await self.client.get(
                f"{self.BASE_URL}/v2/shopping/flight-offers",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()
            
            results = []
            for offer in data.get("data", []):
                price_info = offer.get("price", {})
                first_segment = offer.get("itineraries", [{}])[0].get("segments", [{}])[0]
                
                results.append({
                    "price": float(price_info.get("total", 0)),
                    "currency": price_info.get("currency", "USD"),
                    "airline": first_segment.get("carrierCode"),
                    "flight_number": first_segment.get("number"),
                    "booking_url": None,
                    "api_source": "amadeus",
                    "raw_data": offer
                })
            
            logger.info(f"Amadeus API returned {len(results)} flights", origin=origin, destination=destination)
            return results
            
        except Exception as e:
            logger.error(f"Amadeus API error: {str(e)}")
            return []


class DuffelAPI(FlightAPIBase):
    BASE_URL = "https://api.duffel.com"
    
    def __init__(self):
        super().__init__()
        self.api_token = settings.DUFFEL_API_TOKEN
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        if not self.api_token:
            logger.warning("Duffel API token not configured")
            return []
        
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}",
                "Duffel-Version": "v1"
            }
            
            slices = [{
                "origin": origin,
                "destination": destination,
                "departure_date": departure_date.strftime("%Y-%m-%d")
            }]
            
            if return_date:
                slices.append({
                    "origin": destination,
                    "destination": origin,
                    "departure_date": return_date.strftime("%Y-%m-%d")
                })
            
            payload = {
                "data": {
                    "slices": slices,
                    "passengers": [{"type": "adult"}] * adults,
                    "cabin_class": cabin_class,
                    "max_connections": 2
                }
            }
            
            response = await self.client.post(
                f"{self.BASE_URL}/air/offer_requests",
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            
            offer_request_id = data.get("data", {}).get("id")
            if not offer_request_id:
                return []
            
            await asyncio.sleep(2)
            
            offers_response = await self.client.get(
                f"{self.BASE_URL}/air/offers?offer_request_id={offer_request_id}",
                headers=headers
            )
            offers_response.raise_for_status()
            offers_data = offers_response.json()
            
            results = []
            for offer in offers_data.get("data", [])[:5]:
                first_slice = offer.get("slices", [{}])[0]
                first_segment = first_slice.get("segments", [{}])[0]
                
                results.append({
                    "price": float(offer.get("total_amount", 0)),
                    "currency": offer.get("total_currency", "USD"),
                    "airline": first_segment.get("marketing_carrier", {}).get("iata_code"),
                    "flight_number": first_segment.get("marketing_carrier_flight_number"),
                    "booking_url": None,
                    "api_source": "duffel",
                    "raw_data": offer
                })
            
            logger.info(f"Duffel API returned {len(results)} flights", origin=origin, destination=destination)
            return results
            
        except Exception as e:
            logger.error(f"Duffel API error: {str(e)}")
            return []


class FlightAPIAggregator:
    def __init__(self, enable_scraper: bool = True, proxies: Optional[List[str]] = None):
        self.apis = [
            KiwiAPI(),
            AmadeusAPI(),
            DuffelAPI()
        ]
        self.enable_scraper = enable_scraper
        self.scraper = None
        if enable_scraper:
            try:
                from app.services.web_scraper import ScraperWithFallback
                self.scraper = ScraperWithFallback(proxies)
                logger.info("Web scraper enabled as fallback")
            except ImportError:
                logger.warning("Playwright not installed - scraper disabled")
                self.enable_scraper = False
    
    async def search_all(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        tasks = [
            api.search_flights(origin, destination, departure_date, return_date, adults, cabin_class)
            for api in self.apis
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        all_flights = []
        api_failures = []
        api_successes = []
        
        for idx, result in enumerate(results):
            if isinstance(result, Exception):
                api_failures.append(self.apis[idx].__class__.__name__)
                logger.warning(f"API {self.apis[idx].__class__.__name__} failed: {str(result)}")
            elif isinstance(result, list):
                api_successes.append(self.apis[idx].__class__.__name__)
                if len(result) > 0:
                    all_flights.extend(result)
        
        all_apis_failed = len(api_failures) == len(self.apis)
        
        if all_apis_failed and self.enable_scraper and self.scraper:
            logger.warning("All APIs failed - falling back to web scraper")
            try:
                scraped_flights = await self.scraper.search_flights(
                    origin, destination, departure_date, return_date, adults, cabin_class
                )
                if scraped_flights:
                    all_flights.extend(scraped_flights)
                    logger.info(f"Scraper returned {len(scraped_flights)} flights as fallback")
            except Exception as e:
                logger.error(f"Scraper fallback failed: {str(e)}")
        
        all_flights.sort(key=lambda x: x.get("price", float('inf')))
        
        logger.info(f"Aggregated {len(all_flights)} total flights from all sources")
        return all_flights
    
    async def close_all(self):
        for api in self.apis:
            await api.close()
        if self.scraper:
            await self.scraper.close()

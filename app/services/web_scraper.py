import asyncio
import random
from typing import List, Dict, Any, Optional
from datetime import datetime
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout
import structlog
from app.config import settings

logger = structlog.get_logger()


class ProxyRotator:
    def __init__(self, proxies: Optional[List[str]] = None):
        self.proxies = proxies or []
        self.current_index = 0
    
    def get_next_proxy(self) -> Optional[Dict[str, str]]:
        if not self.proxies:
            return None
        
        proxy_url = self.proxies[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.proxies)
        
        return {"server": proxy_url}
    
    def add_proxies(self, proxies: List[str]):
        self.proxies.extend(proxies)


class FlightScraper:
    def __init__(self, proxies: Optional[List[str]] = None):
        self.proxy_rotator = ProxyRotator(proxies)
        self.max_retries = 3
        self.retry_delay = 2
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        for attempt in range(self.max_retries):
            try:
                logger.info(
                    f"Scraping flights (attempt {attempt + 1}/{self.max_retries})",
                    origin=origin,
                    destination=destination
                )
                
                flights = await self._scrape_google_flights(
                    origin, destination, departure_date, return_date, adults, cabin_class
                )
                
                if flights:
                    logger.info(f"Scraper returned {len(flights)} flights")
                    return flights
                
            except Exception as e:
                logger.warning(
                    f"Scraping attempt {attempt + 1} failed: {str(e)}",
                    origin=origin,
                    destination=destination
                )
                
                if attempt < self.max_retries - 1:
                    delay = self.retry_delay * (2 ** attempt) + random.uniform(0, 1)
                    await asyncio.sleep(delay)
        
        logger.error("All scraping attempts failed", origin=origin, destination=destination)
        return []
    
    async def _scrape_google_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime],
        adults: int,
        cabin_class: str
    ) -> List[Dict[str, Any]]:
        async with async_playwright() as p:
            proxy_config = self.proxy_rotator.get_next_proxy()
            
            browser = await p.chromium.launch(
                headless=True,
                proxy=proxy_config
            )
            
            context = await browser.new_context(
                user_agent=random.choice(self.user_agents),
                viewport={'width': 1920, 'height': 1080}
            )
            
            page = await context.new_page()
            
            try:
                dep_date = departure_date.strftime("%Y-%m-%d")
                
                base_url = "https://www.google.com/travel/flights/search"
                params = [
                    f"f=0",
                    f"hl=en",
                    f"gl=us",
                    f"curr=USD",
                    f"tfs=CBwQAho"
                ]
                
                if return_date:
                    ret_date = return_date.strftime("%Y-%m-%d")
                    url = f"{base_url}?{('&').join(params)}oEgoyMDI1LTEyLTE1agcIARID{origin}cgcIARID{destination}GigSCjIwMjUtMTItMjJqBwgBEgN{destination}cgcIARID{origin}QAFIAXABggELCP___________wFAAUgB"
                else:
                    url = f"{base_url}?{('&').join(params)}oEgoyMDI1LTEyLTE1agcIARID{origin}cgcIARID{destination}QAFIAXABggELCP___________wFAAUgB"
                
                logger.info(f"Scraping Google Flights: {origin} → {destination} on {dep_date}")
                await page.goto(url, wait_until='networkidle', timeout=30000)
                
                await page.wait_for_selector('[jsname="IWWDBc"]', timeout=15000)
                
                await asyncio.sleep(3)
                
                flights = []
                flight_cards = await page.query_selector_all('[jsname="IWWDBc"]')
                
                for card in flight_cards[:10]:
                    try:
                        price_elem = await card.query_selector('[data-gs="*"]')
                        if not price_elem:
                            price_elem = await card.query_selector('span[role="text"]')
                        
                        if price_elem:
                            price_text = await price_elem.inner_text()
                            price_value = float(''.join(filter(str.isdigit, price_text)))
                            
                            flights.append({
                                "price": price_value,
                                "currency": "USD",
                                "airline": "Various",
                                "flight_number": None,
                                "booking_url": url,
                                "api_source": "scraper_google_flights",
                                "raw_data": {"scraped_at": datetime.utcnow().isoformat()}
                            })
                    except Exception as e:
                        logger.debug(f"Error parsing flight card: {str(e)}")
                        continue
                
                return flights
                
            except PlaywrightTimeout:
                logger.warning("Scraping timeout - page took too long to load")
                return []
            except Exception as e:
                logger.error(f"Scraping error: {str(e)}")
                return []
            finally:
                await browser.close()
    
    async def close(self):
        pass


class ScraperWithFallback:
    def __init__(self, proxies: Optional[List[str]] = None):
        self.scraper = FlightScraper(proxies)
    
    async def search_flights(
        self,
        origin: str,
        destination: str,
        departure_date: datetime,
        return_date: Optional[datetime] = None,
        adults: int = 1,
        cabin_class: str = "economy"
    ) -> List[Dict[str, Any]]:
        logger.info("Using web scraper as fallback", origin=origin, destination=destination)
        
        return await self.scraper.search_flights(
            origin, destination, departure_date, return_date, adults, cabin_class
        )
    
    async def close(self):
        await self.scraper.close()

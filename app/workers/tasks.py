from celery import Task
from app.workers.celery_app import celery_app
from app.models.database import SessionLocal
from app.models.models import MonitoredRoute, PriceHistory
from app.services.flight_apis import FlightAPIAggregator
from app.services.price_analyzer import PriceAnalyzer
from app.services.alerts import AlertDispatcher
from datetime import datetime
import structlog
import asyncio

logger = structlog.get_logger()


class DatabaseTask(Task):
    _db = None
    
    @property
    def db(self):
        if self._db is None:
            self._db = SessionLocal()
        return self._db
    
    def after_return(self, *args, **kwargs):
        if self._db is not None:
            self._db.close()


@celery_app.task(bind=True, base=DatabaseTask)
def monitor_all_routes(self):
    logger.info("Starting route monitoring task")
    
    routes = self.db.query(MonitoredRoute).filter(
        MonitoredRoute.is_active == True
    ).all()
    
    logger.info(f"Found {len(routes)} active routes to monitor")
    
    for route in routes:
        try:
            monitor_route.delay(route.id)
        except Exception as e:
            logger.error(f"Failed to queue route {route.id}: {str(e)}")
    
    return {"monitored_routes": len(routes)}


@celery_app.task(bind=True, base=DatabaseTask)
def monitor_route(self, route_id: int):
    logger.info(f"Monitoring route {route_id}")
    
    route = self.db.query(MonitoredRoute).filter(MonitoredRoute.id == route_id).first()
    if not route or not route.is_active:
        logger.warning(f"Route {route_id} not found or inactive")
        return
    
    async def fetch_and_analyze():
        aggregator = FlightAPIAggregator()
        try:
            flights = await aggregator.search_all(
                origin=route.origin,
                destination=route.destination,
                departure_date=route.departure_date,
                return_date=route.return_date,
                adults=route.adults,
                cabin_class=route.cabin_class
            )
            
            if not flights:
                logger.warning(f"No flights found for route {route_id}")
                return
            
            best_flight = flights[0]
            
            price_history = PriceHistory(
                route_id=route_id,
                price=best_flight["price"],
                currency=best_flight["currency"],
                airline=best_flight.get("airline"),
                flight_number=best_flight.get("flight_number"),
                booking_url=best_flight.get("booking_url"),
                api_source=best_flight["api_source"],
                raw_data=best_flight.get("raw_data"),
                checked_at=datetime.utcnow()
            )
            
            self.db.add(price_history)
            self.db.commit()
            
            analyzer = PriceAnalyzer(self.db)
            analysis = analyzer.detect_price_drop(
                route_id=route_id,
                current_price=best_flight["price"],
                currency=best_flight["currency"]
            )
            
            if analysis:
                logger.info(
                    f"Price drop detected for route {route_id}",
                    drop_percentage=analysis.get("drop_from_baseline")
                )
                
                alert = analyzer.create_alert(route_id, best_flight, analysis)
                
                dispatcher = AlertDispatcher()
                alert_data = {
                    "id": alert.id,
                    "alert_type": alert.alert_type,
                    "origin": route.origin,
                    "destination": route.destination,
                    "departure_date": route.departure_date.strftime("%Y-%m-%d"),
                    "return_date": route.return_date.strftime("%Y-%m-%d") if route.return_date else None,
                    "airline": alert.airline,
                    "new_price": alert.new_price,
                    "old_price": alert.old_price,
                    "drop_percentage": alert.drop_percentage,
                    "currency": alert.currency,
                    "booking_url": alert.booking_url
                }
                
                channels_sent = await dispatcher.send_alert(alert_data)
                
                alert.channels_sent = channels_sent
                alert.is_sent = len(channels_sent) > 0
                alert.sent_at = datetime.utcnow() if alert.is_sent else None
                
                self.db.commit()
                
                logger.info(
                    f"Alert {alert.id} sent via channels: {channels_sent}"
                )
            else:
                logger.info(f"No significant price drop for route {route_id}")
        
        finally:
            await aggregator.close_all()
    
    asyncio.run(fetch_and_analyze())
    
    return {"route_id": route_id, "status": "completed"}

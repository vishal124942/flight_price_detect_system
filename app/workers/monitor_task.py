from celery import shared_task
from sqlalchemy.orm import Session
from datetime import datetime
import asyncio
from app.models import MonitoredRoute, PriceHistory, SystemLog
from app.models.database import SessionLocal
from app.services.flight_apis import FlightAPIAggregator
from app.services.price_analyzer import PriceAnalyzer
from app.services.alerts import AlertDispatcher
from app.config import settings
import structlog

logger = structlog.get_logger()


def log_to_db(db: Session, level: str, service: str, message: str, details: dict = None):
    try:
        log = SystemLog(
            level=level,
            service=service,
            message=message,
            details=details or {}
        )
        db.add(log)
        db.commit()
    except Exception as e:
        logger.error(f"Failed to write system log: {str(e)}")
        db.rollback()


@shared_task(name="monitor_prices")
def monitor_prices():
    db = SessionLocal()
    
    try:
        log_to_db(db, "INFO", "monitor_task", "Starting price monitoring cycle")
        
        active_routes = db.query(MonitoredRoute).filter(
            MonitoredRoute.is_active == True,
            MonitoredRoute.departure_date >= datetime.utcnow()
        ).all()
        
        logger.info(f"Monitoring {len(active_routes)} active routes")
        log_to_db(db, "INFO", "monitor_task", f"Found {len(active_routes)} active routes to monitor")
        
        for route in active_routes:
            try:
                asyncio.run(check_route_prices(route, db))
            except Exception as e:
                error_msg = f"Error monitoring route {route.id}: {str(e)}"
                logger.error(error_msg)
                log_to_db(db, "ERROR", "monitor_task", error_msg, {
                    "route_id": route.id,
                    "origin": route.origin,
                    "destination": route.destination
                })
        
        log_to_db(db, "INFO", "monitor_task", "Price monitoring cycle completed")
        
    except Exception as e:
        error_msg = f"Monitor task failed: {str(e)}"
        logger.error(error_msg)
        log_to_db(db, "ERROR", "monitor_task", error_msg)
    finally:
        db.close()


async def check_route_prices(route: MonitoredRoute, db: Session):
    proxies = settings.get_scraper_proxies if hasattr(settings, 'get_scraper_proxies') else []
    
    aggregator = FlightAPIAggregator(
        enable_scraper=settings.ENABLE_SCRAPER,
        proxies=proxies
    )
    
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
            logger.warning(f"No flights found for route {route.id}")
            log_to_db(db, "WARNING", "price_check", f"No flights found for route {route.id}", {
                "route_id": route.id,
                "origin": route.origin,
                "destination": route.destination
            })
            return
        
        cheapest_flight = min(flights, key=lambda x: x['price'])
        
        price_record = PriceHistory(
            route_id=route.id,
            price=cheapest_flight['price'],
            currency=cheapest_flight.get('currency', 'USD'),
            airline=cheapest_flight.get('airline'),
            flight_number=cheapest_flight.get('flight_number'),
            booking_url=cheapest_flight.get('booking_url'),
            api_source=cheapest_flight.get('api_source', 'unknown'),
            raw_data=cheapest_flight.get('raw_data')
        )
        db.add(price_record)
        db.commit()
        
        log_to_db(db, "INFO", "price_check", f"Price recorded for route {route.id}", {
            "route_id": route.id,
            "price": cheapest_flight['price'],
            "api_source": cheapest_flight.get('api_source')
        })
        
        analyzer = PriceAnalyzer(db)
        analysis = analyzer.detect_price_drop(
            route_id=route.id,
            current_price=cheapest_flight['price'],
            currency=cheapest_flight.get('currency', 'USD')
        )
        
        if analysis:
            logger.info(f"Price alert detected for route {route.id}", alert_type=analysis['alert_type'])
            
            alert = analyzer.create_alert(route.id, cheapest_flight, analysis)
            
            log_to_db(db, "INFO", "alert_created", f"Alert created for route {route.id}", {
                "route_id": route.id,
                "alert_id": alert.id,
                "alert_type": analysis['alert_type'],
                "drop_percentage": analysis.get('drop_from_baseline', 0)
            })
            
            alert_data = {
                "id": alert.id,
                "route_id": route.id,
                "origin": route.origin,
                "destination": route.destination,
                "departure_date": route.departure_date.strftime("%Y-%m-%d"),
                "return_date": route.return_date.strftime("%Y-%m-%d") if route.return_date else None,
                "alert_type": alert.alert_type,
                "old_price": alert.old_price,
                "new_price": alert.new_price,
                "drop_percentage": alert.drop_percentage,
                "currency": alert.currency,
                "airline": alert.airline,
                "booking_url": alert.booking_url
            }
            
            dispatcher = AlertDispatcher()
            channels = await dispatcher.send_alert(alert_data)
            
            if channels:
                alert.is_sent = True
                alert.channels_sent = channels
                alert.sent_at = datetime.utcnow()
                db.commit()
                
                log_to_db(db, "INFO", "alert_sent", f"Alert sent for route {route.id}", {
                    "alert_id": alert.id,
                    "channels": channels
                })
        
    except Exception as e:
        error_msg = f"Error checking prices for route {route.id}: {str(e)}"
        logger.error(error_msg)
        log_to_db(db, "ERROR", "price_check", error_msg, {
            "route_id": route.id
        })
    finally:
        await aggregator.close_all()

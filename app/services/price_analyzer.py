from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.models import PriceHistory, PriceBaseline, MonitoredRoute, PriceAlert
from app.config import settings
import structlog

logger = structlog.get_logger()


class PriceAnalyzer:
    def __init__(self, db: Session):
        self.db = db
    
    def calculate_baseline(self, route_id: int) -> Optional[PriceBaseline]:
        cutoff_date = datetime.utcnow() - timedelta(days=settings.BASELINE_DAYS)
        
        history = self.db.query(PriceHistory).filter(
            PriceHistory.route_id == route_id,
            PriceHistory.checked_at >= cutoff_date
        ).all()
        
        if not history:
            logger.info(f"No price history found for route {route_id}")
            return None
        
        prices = [h.price for h in history]
        
        baseline = self.db.query(PriceBaseline).filter(
            PriceBaseline.route_id == route_id
        ).first()
        
        if not baseline:
            baseline = PriceBaseline(route_id=route_id)
            self.db.add(baseline)
        
        baseline.average_price = sum(prices) / len(prices)
        baseline.min_price = min(prices)
        baseline.max_price = max(prices)
        baseline.sample_count = len(prices)
        baseline.currency = history[0].currency
        baseline.calculated_at = datetime.utcnow()
        baseline.updated_at = datetime.utcnow()
        
        self.db.commit()
        self.db.refresh(baseline)
        
        logger.info(
            f"Baseline calculated for route {route_id}",
            avg_price=baseline.average_price,
            min_price=baseline.min_price,
            max_price=baseline.max_price,
            samples=baseline.sample_count
        )
        
        return baseline
    
    def detect_price_drop(
        self,
        route_id: int,
        current_price: float,
        currency: str = "USD"
    ) -> Optional[Dict[str, Any]]:
        route = self.db.query(MonitoredRoute).filter(MonitoredRoute.id == route_id).first()
        if not route:
            return None
        
        baseline = self.db.query(PriceBaseline).filter(
            PriceBaseline.route_id == route_id
        ).first()
        
        if not baseline:
            baseline = self.calculate_baseline(route_id)
        
        if not baseline:
            logger.info(f"Cannot detect price drop: no baseline for route {route_id}")
            return None
        
        recent_history = self.db.query(PriceHistory).filter(
            PriceHistory.route_id == route_id
        ).order_by(PriceHistory.checked_at.desc()).limit(5).all()
        
        if recent_history:
            recent_avg = sum(h.price for h in recent_history) / len(recent_history)
            drop_from_recent = ((recent_avg - current_price) / recent_avg) * 100
        else:
            recent_avg = baseline.average_price
            drop_from_recent = 0
        
        drop_from_baseline = ((baseline.average_price - current_price) / baseline.average_price) * 100
        drop_from_min = ((baseline.min_price - current_price) / baseline.min_price) * 100 if baseline.min_price > 0 else 0
        
        is_error_fare = drop_from_baseline >= settings.ERROR_FARE_THRESHOLD
        
        is_significant_drop = (
            drop_from_recent >= route.drop_threshold or
            drop_from_baseline >= route.drop_threshold
        )
        
        if is_error_fare or is_significant_drop:
            return {
                "alert_type": "error_fare" if is_error_fare else "price_drop",
                "current_price": current_price,
                "baseline_price": baseline.average_price,
                "recent_avg_price": recent_avg,
                "drop_from_baseline": drop_from_baseline,
                "drop_from_recent": drop_from_recent,
                "drop_from_min": drop_from_min,
                "is_error_fare": is_error_fare,
                "currency": currency,
                "confidence": self._calculate_confidence(drop_from_baseline, baseline.sample_count)
            }
        
        return None
    
    def _calculate_confidence(self, drop_percentage: float, sample_count: int) -> float:
        if sample_count < 3:
            return 0.3
        elif sample_count < 10:
            base_confidence = 0.5
        elif sample_count < 30:
            base_confidence = 0.7
        else:
            base_confidence = 0.9
        
        if drop_percentage >= 70:
            return min(base_confidence + 0.1, 1.0)
        elif drop_percentage >= 50:
            return base_confidence
        else:
            return max(base_confidence - 0.1, 0.3)
    
    def create_alert(
        self,
        route_id: int,
        flight_data: Dict[str, Any],
        analysis: Dict[str, Any]
    ) -> PriceAlert:
        route = self.db.query(MonitoredRoute).filter(MonitoredRoute.id == route_id).first()
        
        alert = PriceAlert(
            route_id=route_id,
            alert_type=analysis["alert_type"],
            old_price=analysis.get("recent_avg_price"),
            new_price=analysis["current_price"],
            drop_percentage=analysis.get("drop_from_baseline", 0),
            currency=analysis["currency"],
            airline=flight_data.get("airline"),
            booking_url=flight_data.get("booking_url"),
            message=self._format_alert_message(route, analysis, flight_data),
            is_sent=False
        )
        
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        
        logger.info(
            f"Alert created for route {route_id}",
            alert_id=alert.id,
            alert_type=alert.alert_type,
            drop_percentage=alert.drop_percentage
        )
        
        return alert
    
    def _format_alert_message(
        self,
        route: MonitoredRoute,
        analysis: Dict[str, Any],
        flight_data: Dict[str, Any]
    ) -> str:
        if analysis["alert_type"] == "error_fare":
            return (
                f"ERROR FARE DETECTED! {route.origin} to {route.destination} "
                f"for {analysis['currency']} {analysis['current_price']:.2f} "
                f"({analysis['drop_from_baseline']:.1f}% below average)"
            )
        else:
            return (
                f"Price drop on {route.origin} to {route.destination}: "
                f"{analysis['currency']} {analysis['current_price']:.2f} "
                f"(down {analysis['drop_from_baseline']:.1f}%)"
            )

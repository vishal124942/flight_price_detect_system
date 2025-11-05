import pytest
from datetime import datetime, timedelta
from app.services.price_analyzer import PriceAnalyzer
from app.models.models import MonitoredRoute, PriceHistory, PriceBaseline


class TestPriceAnalyzer:
    def test_calculate_baseline(self, db_session):
        route = MonitoredRoute(
            origin="NYC",
            destination="LON",
            departure_date=datetime.utcnow() + timedelta(days=30),
            drop_threshold=15.0
        )
        db_session.add(route)
        db_session.commit()
        
        prices = [500, 520, 510, 530, 515]
        for price in prices:
            history = PriceHistory(
                route_id=route.id,
                price=price,
                currency="USD",
                api_source="test"
            )
            db_session.add(history)
        db_session.commit()
        
        analyzer = PriceAnalyzer(db_session)
        baseline = analyzer.calculate_baseline(route.id)
        
        assert baseline is not None
        assert baseline.average_price == sum(prices) / len(prices)
        assert baseline.min_price == min(prices)
        assert baseline.max_price == max(prices)
        assert baseline.sample_count == len(prices)
    
    def test_detect_price_drop(self, db_session):
        route = MonitoredRoute(
            origin="NYC",
            destination="LON",
            departure_date=datetime.utcnow() + timedelta(days=30),
            drop_threshold=20.0
        )
        db_session.add(route)
        db_session.commit()
        
        baseline_price = 500
        for _ in range(5):
            history = PriceHistory(
                route_id=route.id,
                price=baseline_price,
                currency="USD",
                api_source="test"
            )
            db_session.add(history)
        db_session.commit()
        
        analyzer = PriceAnalyzer(db_session)
        baseline = analyzer.calculate_baseline(route.id)
        
        current_price = 250
        analysis = analyzer.detect_price_drop(route.id, current_price)
        
        assert analysis is not None
        assert analysis["alert_type"] == "error_fare"
        assert analysis["current_price"] == current_price
        assert analysis["drop_from_baseline"] >= 40.0
    
    def test_no_price_drop(self, db_session):
        route = MonitoredRoute(
            origin="NYC",
            destination="LON",
            departure_date=datetime.utcnow() + timedelta(days=30),
            drop_threshold=20.0
        )
        db_session.add(route)
        db_session.commit()
        
        baseline_price = 500
        for _ in range(5):
            history = PriceHistory(
                route_id=route.id,
                price=baseline_price,
                currency="USD",
                api_source="test"
            )
            db_session.add(history)
        db_session.commit()
        
        analyzer = PriceAnalyzer(db_session)
        current_price = 495
        analysis = analyzer.detect_price_drop(route.id, current_price)
        
        assert analysis is None

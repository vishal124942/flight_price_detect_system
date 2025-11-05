import pytest
from unittest.mock import Mock, patch, AsyncMock
from app.services.alerts import AlertDispatcher


class TestAlertDispatcher:
    def test_telegram_formatting(self):
        dispatcher = AlertDispatcher()
        
        alert_data = {
            "id": 1,
            "alert_type": "error_fare",
            "origin": "NYC",
            "destination": "LON",
            "departure_date": "2025-12-15",
            "airline": "BA",
            "new_price": 350.0,
            "old_price": 650.0,
            "drop_percentage": 46.2,
            "currency": "USD",
            "booking_url": "https://test.com"
        }
        
        message = dispatcher._format_telegram_message(alert_data)
        
        assert "ERROR FARE DETECTED" in message
        assert "NYC" in message
        assert "LON" in message
        assert "350.00" in message
        assert "46.2" in message
    
    def test_email_formatting(self):
        dispatcher = AlertDispatcher()
        
        alert_data = {
            "alert_type": "price_drop",
            "origin": "SFO",
            "destination": "TYO",
            "departure_date": "2025-12-20",
            "airline": "ANA",
            "new_price": 800.0,
            "old_price": 1000.0,
            "drop_percentage": 20.0,
            "currency": "USD"
        }
        
        html = dispatcher._format_email_html(alert_data)
        
        assert "Price Drop Alert" in html
        assert "SFO" in html
        assert "TYO" in html
        assert "800.00" in html
    
    def test_dispatcher_initialization(self):
        dispatcher = AlertDispatcher()
        
        assert hasattr(dispatcher, 'telegram_enabled')
        assert hasattr(dispatcher, 'email_enabled')
        assert hasattr(dispatcher, 'webhook_enabled')

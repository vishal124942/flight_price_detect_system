import pytest
from fastapi.testclient import TestClient
from datetime import datetime, timedelta
from app.main import app
from app.models.database import Base, engine


client = TestClient(app)


class TestAPIRoutes:
    def test_health_check(self):
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "timestamp" in data
    
    def test_root_endpoint(self):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_create_monitored_route(self):
        route_data = {
            "origin": "NYC",
            "destination": "LON",
            "departure_date": (datetime.utcnow() + timedelta(days=30)).isoformat(),
            "cabin_class": "economy",
            "adults": 2,
            "drop_threshold": 20.0
        }
        response = client.post("/api/v1/routes", json=route_data)
        assert response.status_code == 201
        data = response.json()
        assert data["origin"] == "NYC"
        assert data["destination"] == "LON"
        assert data["is_active"] is True
        assert "id" in data
    
    def test_list_monitored_routes(self):
        response = client.get("/api/v1/routes")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_nonexistent_route(self):
        response = client.get("/api/v1/routes/99999")
        assert response.status_code == 404
    
    def test_delete_route(self):
        route_data = {
            "origin": "LAX",
            "destination": "TYO",
            "departure_date": (datetime.utcnow() + timedelta(days=45)).isoformat(),
            "adults": 1,
            "drop_threshold": 15.0
        }
        create_response = client.post("/api/v1/routes", json=route_data)
        route_id = create_response.json()["id"]
        
        delete_response = client.delete(f"/api/v1/routes/{route_id}")
        assert delete_response.status_code == 204
        
        get_response = client.get(f"/api/v1/routes/{route_id}")
        assert get_response.json()["is_active"] is False
    
    def test_list_alerts(self):
        response = client.get("/api/v1/alerts")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_nonexistent_alert(self):
        response = client.get("/api/v1/alerts/99999")
        assert response.status_code == 404

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from datetime import datetime, timedelta
from pydantic import BaseModel, Field
from app.models import get_db, MonitoredRoute, PriceAlert
import structlog

logger = structlog.get_logger()

router = APIRouter()


class MonitoredRouteCreate(BaseModel):
    origin: str = Field(..., description="Origin airport code (IATA)")
    destination: str = Field(..., description="Destination airport code (IATA)")
    departure_date: str = Field(..., description="Departure date (YYYY-MM-DD)")
    return_date: str | None = Field(None, description="Return date (YYYY-MM-DD, optional)")
    cabin_class: str = Field("economy", description="Cabin class: economy, business, first")
    adults: int = Field(1, ge=1, le=9, description="Number of adult passengers")
    children: int = Field(0, ge=0, le=9, description="Number of children")
    infants: int = Field(0, ge=0, le=9, description="Number of infants")
    drop_threshold: float = Field(15.0, ge=0, le=100, description="Minimum price drop % to trigger alert")


class MonitoredRouteResponse(BaseModel):
    id: int
    origin: str
    destination: str
    departure_date: datetime
    return_date: datetime | None
    cabin_class: str
    adults: int
    children: int
    infants: int
    drop_threshold: float
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class PriceAlertResponse(BaseModel):
    id: int
    route_id: int
    alert_type: str
    old_price: float | None
    new_price: float
    drop_percentage: float | None
    currency: str
    airline: str | None
    booking_url: str | None
    message: str
    channels_sent: List[str]
    is_sent: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/routes", response_model=MonitoredRouteResponse, status_code=status.HTTP_201_CREATED)
async def create_monitored_route(
    route_data: MonitoredRouteCreate,
    db: Session = Depends(get_db)
):
    # Convert string dates to datetime objects
    route_dict = route_data.dict()
    route_dict['departure_date'] = datetime.fromisoformat(route_dict['departure_date'])
    if route_dict.get('return_date'):
        route_dict['return_date'] = datetime.fromisoformat(route_dict['return_date'])
    
    route = MonitoredRoute(**route_dict)
    db.add(route)
    db.commit()
    db.refresh(route)
    
    logger.info(f"Created monitored route {route.id}: {route.origin} → {route.destination}")
    return route


@router.get("/routes", response_model=List[MonitoredRouteResponse])
async def list_monitored_routes(
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    query = db.query(MonitoredRoute)
    if active_only:
        query = query.filter(MonitoredRoute.is_active == True)
    routes = query.all()
    return routes


@router.get("/routes/{route_id}", response_model=MonitoredRouteResponse)
async def get_monitored_route(route_id: int, db: Session = Depends(get_db)):
    route = db.query(MonitoredRoute).filter(MonitoredRoute.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    return route


@router.delete("/routes/{route_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_monitored_route(route_id: int, db: Session = Depends(get_db)):
    route = db.query(MonitoredRoute).filter(MonitoredRoute.id == route_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Route not found")
    
    route.is_active = False
    db.commit()
    
    logger.info(f"Deactivated monitored route {route_id}")
    return None


@router.get("/alerts", response_model=List[PriceAlertResponse])
async def list_alerts(
    route_id: int | None = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(PriceAlert)
    if route_id:
        query = query.filter(PriceAlert.route_id == route_id)
    
    alerts = query.order_by(PriceAlert.created_at.desc()).limit(limit).all()
    return alerts


@router.get("/alerts/{alert_id}", response_model=PriceAlertResponse)
async def get_alert(alert_id: int, db: Session = Depends(get_db)):
    alert = db.query(PriceAlert).filter(PriceAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.get("/dashboard/stats")
async def get_dashboard_stats(db: Session = Depends(get_db)):
    total_routes = db.query(func.count(MonitoredRoute.id)).scalar()
    active_routes = db.query(func.count(MonitoredRoute.id)).filter(
        MonitoredRoute.is_active == True
    ).scalar()
    total_alerts = db.query(func.count(PriceAlert.id)).scalar()
    
    one_day_ago = datetime.utcnow() - timedelta(days=1)
    recent_alerts = db.query(func.count(PriceAlert.id)).filter(
        PriceAlert.created_at >= one_day_ago
    ).scalar()
    
    return {
        "total_routes": total_routes or 0,
        "active_routes": active_routes or 0,
        "total_alerts": total_alerts or 0,
        "recent_alerts": recent_alerts or 0,
    }


@router.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

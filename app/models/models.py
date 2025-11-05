from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from app.models.database import Base


class MonitoredRoute(Base):
    __tablename__ = "monitored_routes"
    
    id = Column(Integer, primary_key=True, index=True)
    origin = Column(String, nullable=False, index=True)
    destination = Column(String, nullable=False, index=True)
    departure_date = Column(DateTime, nullable=False, index=True)
    return_date = Column(DateTime, nullable=True)
    cabin_class = Column(String, default="economy")
    adults = Column(Integer, default=1)
    children = Column(Integer, default=0)
    infants = Column(Integer, default=0)
    drop_threshold = Column(Float, default=15.0)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    price_history = relationship("PriceHistory", back_populates="route", cascade="all, delete-orphan")
    alerts = relationship("PriceAlert", back_populates="route", cascade="all, delete-orphan")
    baseline = relationship("PriceBaseline", back_populates="route", uselist=False, cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_route_lookup', 'origin', 'destination', 'departure_date', 'is_active'),
    )


class PriceHistory(Base):
    __tablename__ = "price_history"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("monitored_routes.id"), nullable=False, index=True)
    price = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    airline = Column(String, nullable=True)
    flight_number = Column(String, nullable=True)
    booking_url = Column(String, nullable=True)
    api_source = Column(String, nullable=False)
    raw_data = Column(JSON, nullable=True)
    checked_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    route = relationship("MonitoredRoute", back_populates="price_history")
    
    __table_args__ = (
        Index('idx_price_lookup', 'route_id', 'checked_at'),
    )


class PriceAlert(Base):
    __tablename__ = "price_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("monitored_routes.id"), nullable=False, index=True)
    alert_type = Column(String, nullable=False)
    old_price = Column(Float, nullable=True)
    new_price = Column(Float, nullable=False)
    drop_percentage = Column(Float, nullable=True)
    currency = Column(String, default="USD")
    airline = Column(String, nullable=True)
    booking_url = Column(String, nullable=True)
    message = Column(String, nullable=False)
    channels_sent = Column(JSON, default=list)
    is_sent = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    sent_at = Column(DateTime, nullable=True)
    
    route = relationship("MonitoredRoute", back_populates="alerts")
    
    __table_args__ = (
        Index('idx_alert_status', 'is_sent', 'created_at'),
    )


class PriceBaseline(Base):
    __tablename__ = "price_baselines"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("monitored_routes.id"), nullable=False, unique=True, index=True)
    average_price = Column(Float, nullable=False)
    min_price = Column(Float, nullable=False)
    max_price = Column(Float, nullable=False)
    sample_count = Column(Integer, default=0)
    currency = Column(String, default="USD")
    calculated_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    route = relationship("MonitoredRoute", back_populates="baseline")

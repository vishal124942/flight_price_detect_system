from sqlalchemy import Column, Integer, String, DateTime, JSON, Index
from datetime import datetime
from app.models.database import Base


class SystemLog(Base):
    __tablename__ = "system_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    level = Column(String, nullable=False, index=True)
    service = Column(String, nullable=False, index=True)
    message = Column(String, nullable=False)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    __table_args__ = (
        Index('idx_log_lookup', 'level', 'service', 'created_at'),
    )

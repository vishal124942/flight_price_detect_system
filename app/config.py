from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Flight APIs
    KIWI_API_KEY: Optional[str] = None
    AMADEUS_API_KEY: Optional[str] = None
    AMADEUS_API_SECRET: Optional[str] = None
    DUFFEL_API_TOKEN: Optional[str] = None
    
    # Telegram
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None
    
    # Email
    EMAIL_PROVIDER: str = "sendgrid"
    SENDGRID_API_KEY: Optional[str] = None
    RESEND_API_KEY: Optional[str] = None
    EMAIL_FROM: str = "alerts@flightmonitor.com"
    EMAIL_TO: Optional[str] = None
    
    # Webhook
    WEBHOOK_URL: Optional[str] = None
    
    # Application
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    LOG_LEVEL: str = "INFO"
    MONITOR_INTERVAL_MINUTES: int = 15
    
    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    
    # Price Analysis
    MIN_DROP_THRESHOLD: float = 15.0
    ERROR_FARE_THRESHOLD: float = 40.0
    BASELINE_DAYS: int = 30
    
    # Web Scraper (Fallback)
    ENABLE_SCRAPER: bool = True
    SCRAPER_PROXIES: str = ""
    
    @property
    def get_scraper_proxies(self):
        if self.SCRAPER_PROXIES:
            return [p.strip() for p in self.SCRAPER_PROXIES.split(",") if p.strip()]
        return []
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


settings = Settings()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router
from app.models.database import Base, engine
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Flight Price Monitor API",
    description="Monitors flight prices and detects price drops and error fares",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1", tags=["routes"])

@app.get("/")
async def root():
    return {
        "message": "Flight Price Monitor API",
        "version": "1.0.0",
        "docs": "/docs"
    }

logger.info("Flight Price Monitor API started")

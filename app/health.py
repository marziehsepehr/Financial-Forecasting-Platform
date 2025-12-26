"""Health Checks"""
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"

@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy")

@router.get("/ready")
async def ready():
    return {"status": "ready"}

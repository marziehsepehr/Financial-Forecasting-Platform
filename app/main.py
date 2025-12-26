"""Main FastAPI Application"""
from fastapi import FastAPI, Request
from prometheus_client import make_asgi_app
import structlog
from contextlib import asynccontextmanager
import time

from app.config import get_settings
from app.health import router as health_router
from app.api.predictions import router as predictions_router
from app.observability.logging import setup_logging
from app.observability.metrics import setup_metrics, metrics
from app.observability.tracing import setup_tracing, instrument_app
from app.models.model_registry import ModelRegistry
from app.data.data_service import DataService

setup_logging()
logger = structlog.get_logger()

model_registry = ModelRegistry()
data_service = DataService()

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("application_starting")
    setup_tracing()
    setup_metrics()
    await data_service.initialize()
    await model_registry.load_models()
    logger.info("application_ready")
    yield
    logger.info("application_shutting_down")
    await model_registry.cleanup()
    await data_service.cleanup()
    logger.info("application_stopped")

app = FastAPI(title="Financial Forecasting Platform", version="1.0.0", lifespan=lifespan)

setup_tracing()
instrument_app(app)

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

app.include_router(health_router)
app.include_router(predictions_router, prefix="/api/v1", tags=["predictions"])

@app.middleware("http")
async def observability_middleware(request: Request, call_next):
    import uuid
    correlation_id = request.headers.get("X-Correlation-ID", str(uuid.uuid4()))
    logger_ctx = logger.bind(correlation_id=correlation_id, method=request.method, path=request.url.path)
    start = time.time()
    try:
        response = await call_next(request)
        duration = time.time() - start
        logger_ctx.info("request_completed", status=response.status_code, duration=duration)
        metrics.request_duration.labels(method=request.method, endpoint=request.url.path, status=response.status_code).observe(duration)
        metrics.request_count.labels(method=request.method, endpoint=request.url.path, status=response.status_code).inc()
        response.headers["X-Correlation-ID"] = correlation_id
        return response
    except Exception as e:
        duration = time.time() - start
        logger_ctx.error("request_failed", error=str(e), duration=duration)
        raise

@app.get("/")
async def root():
    return {"service": "financial-forecasting-platform", "version": "1.0.0", "status": "healthy", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(app, host=settings.host, port=settings.port)

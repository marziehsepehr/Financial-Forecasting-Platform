"""REAL Predictions API"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict
import structlog
from app.observability.metrics import metrics
from app.models.risk_scorer import get_risk_scorer
import time

logger = structlog.get_logger()
router = APIRouter()

@router.post("/api/v1/assess/risk")
async def assess_risk(symbol: str = "AAPL"):
    """Assess risk level for a stock"""
    try:
        # Get data
        data_service = get_data_service()
        historical_data = await data_service.get_historical_data(
            symbol=symbol,
            period="3mo"
        )
        
        if historical_data.empty:
            raise HTTPException(status_code=404, detail="No data found")
        
        # Assess risk
        risk_scorer = get_risk_scorer()
        assessment = risk_scorer.assess_stock(symbol, historical_data)
        
        return assessment
        
    except Exception as e:
        logger.error("risk_assessment_failed", symbol=symbol, error=str(e))
        raise HTTPException(status_code=500, detail=str(e))
class PricePredictionRequest(BaseModel):
    symbol: str = Field(..., description="Stock symbol (e.g., AAPL)")
    days_ahead: int = Field(default=1, ge=1, le=30)

class PricePredictionResponse(BaseModel):
    symbol: str
    current_price: float
    predicted_price: float
    confidence_interval: Dict[str, float]
    confidence_score: float
    prediction_date: str
    model_used: str
    features_used: list

@router.post("/predict/price", response_model=PricePredictionResponse)
async def predict_price(request: PricePredictionRequest):
    """REAL price prediction endpoint"""
    from app.main import model_registry, data_service
    
    logger.info("price_prediction_requested", symbol=request.symbol)
    start = time.time()
    
    try:
        # Get REAL data
        historical = await data_service.get_historical_data(request.symbol, days=90)
        if historical is None or len(historical) == 0:
            raise HTTPException(404, f"No data found for {request.symbol}")
        
        # Get model
        model = model_registry.get_model("price_predictor")
        if model is None:
            raise HTTPException(503, "Model not available")
        
        # REAL prediction
        prediction = await model.predict({
            "symbol": request.symbol,
            "historical_data": historical,
            "days_ahead": request.days_ahead
        })
        
        # Metrics
        duration = time.time() - start
        metrics.model_inference_duration.labels(model_type="price_predictor", symbol=request.symbol).observe(duration)
        metrics.model_prediction_count.labels(model_type="price_predictor", symbol=request.symbol).inc()
        
        logger.info("prediction_completed", symbol=request.symbol, duration=duration)
        
        return PricePredictionResponse(
            symbol=request.symbol,
            current_price=historical["close"].iloc[-1],
            predicted_price=prediction["predicted_price"],
            confidence_interval=prediction["confidence_interval"],
            confidence_score=prediction["confidence_score"],
            prediction_date=prediction["prediction_date"],
            model_used="prophet_v1",
            features_used=prediction["features_used"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("prediction_failed", symbol=request.symbol, error=str(e))
        raise HTTPException(500, f"Prediction failed: {str(e)}")

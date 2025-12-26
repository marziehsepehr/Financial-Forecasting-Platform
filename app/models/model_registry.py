"""Model Registry"""
from typing import Dict, Optional
import structlog
from app.models.price_predictor import PricePredictorModel

logger = structlog.get_logger()

class ModelRegistry:
    def __init__(self):
        self.models: Dict[str, any] = {}
        logger.info("model_registry_initialized")
    
    async def load_models(self):
        """Load all models"""
        try:
            self.models["price_predictor"] = PricePredictorModel()
            logger.info("models_loaded", count=len(self.models))
        except Exception as e:
            logger.error("model_loading_failed", error=str(e))
            raise
    
    def get_model(self, name: str) -> Optional[any]:
        return self.models.get(name)
    
    async def cleanup(self):
        self.models.clear()
        logger.info("models_unloaded")

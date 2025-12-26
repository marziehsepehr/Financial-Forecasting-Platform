"""Real Data Service - Yahoo Finance"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import structlog
import asyncio
from app.observability.metrics import metrics

logger = structlog.get_logger()

class DataService:
    def __init__(self):
        self.cache = {}
        logger.info("data_service_initialized")
    
    async def initialize(self):
        logger.info("data_service_starting")
        try:
            test = await self.get_historical_data("AAPL", 1)
            if test is not None:
                logger.info("data_service_ready")
        except Exception as e:
            logger.warning("test_failed", error=str(e))
    
    async def cleanup(self):
        self.cache.clear()
        logger.info("data_service_stopped")
    
    async def get_historical_data(self, symbol: str, days: int = 90) -> Optional[pd.DataFrame]:
        """Fetch REAL data from Yahoo Finance"""
        import time
        start = time.time()
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            df = await loop.run_in_executor(None, lambda: ticker.history(start=start_date, end=end_date))
            if df.empty:
                return None
            df = df.reset_index()
            df.columns = [c.lower() for c in df.columns]
            duration = time.time() - start
            metrics.data_fetch_duration.labels(data_source="yahoo_finance", status="success").observe(duration)
            logger.info("data_fetched", symbol=symbol, records=len(df), duration=duration)
            return df
        except Exception as e:
            logger.error("data_fetch_failed", symbol=symbol, error=str(e))
            return None
    
    async def get_current_price(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current REAL price"""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            info = await loop.run_in_executor(None, lambda: ticker.info)
            return {
                "symbol": symbol,
                "price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "volume": info.get("volume", 0),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error("price_failed", symbol=symbol, error=str(e))
            return None

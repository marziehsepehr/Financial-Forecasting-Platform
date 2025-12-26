"""Real Feature Engineering with Technical Indicators"""
import pandas as pd
import ta
import structlog
from app.observability.metrics import metrics

logger = structlog.get_logger()

class FeatureEngineer:
    @staticmethod
    def compute_features(df: pd.DataFrame) -> pd.DataFrame:
        """Compute REAL technical indicators"""
        import time
        start = time.time()
        try:
            data = df.copy()
            # Trend
            data['sma_20'] = ta.trend.sma_indicator(data['close'], window=20)
            data['ema_12'] = ta.trend.ema_indicator(data['close'], window=12)
            # Momentum
            data['rsi'] = ta.momentum.rsi(data['close'], window=14)
            # Volatility
            bb = ta.volatility.BollingerBands(data['close'])
            data['bb_high'] = bb.bollinger_hband()
            data['bb_low'] = bb.bollinger_lband()
            # Fill NaN
            data = data.fillna(method='bfill').fillna(0)
            duration = time.time() - start
            metrics.feature_computation_duration.labels(feature_type="technical").observe(duration)
            logger.info("features_computed", duration=duration)
            return data
        except Exception as e:
            logger.error("feature_failed", error=str(e))
            return df

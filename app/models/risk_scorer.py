"""Risk Scoring Model for Stock Analysis"""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from typing import Dict, List, Optional
import structlog
from datetime import datetime

from app.observability.metrics import (
    model_inference_duration,
    model_prediction_count,
    prediction_confidence_score,
    model_error_count
)

logger = structlog.get_logger()


class RiskScorer:
    """
    Risk scoring model that classifies stocks into risk categories.
    
    Risk Levels:
    - Low (0): Safe investments
    - Medium (1): Moderate risk
    - High (2): High volatility/risk
    """
    
    def __init__(self):
        self.model: Optional[RandomForestClassifier] = None
        self.risk_labels = {
            0: "low",
            1: "medium", 
            2: "high"
        }
        self.feature_names = [
            "volatility_30d",
            "sharpe_ratio",
            "max_drawdown",
            "beta",
            "volume_trend",
            "price_momentum"
        ]
        self._initialize_model()
        
    def _initialize_model(self):
        """Initialize or load the risk scoring model"""
        try:
            # For demo: create a simple model
            # In production: load from saved model file
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
            
            # Train with dummy data for demo
            # In production: load pre-trained model
            self._train_dummy_model()
            
            logger.info("risk_scorer_initialized", model_type="random_forest")
            
        except Exception as e:
            logger.error("risk_scorer_init_failed", error=str(e))
            model_error_count.labels(
                model_type="risk_scorer",
                error_type="initialization"
            ).inc()
            raise
    
    def _train_dummy_model(self):
        """Train model with synthetic data (for demo only)"""
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        # Features
        X = np.random.randn(n_samples, len(self.feature_names))
        
        # Labels based on simple rules
        y = np.zeros(n_samples, dtype=int)
        
        # High risk: high volatility OR low Sharpe ratio
        high_risk = (X[:, 0] > 1.5) | (X[:, 1] < -0.5)
        y[high_risk] = 2
        
        # Medium risk
        medium_risk = ((X[:, 0] > 0.5) & (X[:, 0] <= 1.5)) | \
                      ((X[:, 1] >= -0.5) & (X[:, 1] < 0.5))
        y[medium_risk] = 1
        
        # Train model
        self.model.fit(X, y)
        logger.info("dummy_model_trained", samples=n_samples)
    
    def calculate_features(self, data: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate risk features from historical price data.
        
        Args:
            data: DataFrame with columns ['date', 'close', 'volume']
            
        Returns:
            Dictionary of calculated features
        """
        try:
            if len(data) < 30:
                raise ValueError("Need at least 30 days of data")
            
            prices = data['close'].values
            volumes = data['volume'].values if 'volume' in data else np.ones(len(prices))
            returns = np.diff(prices) / prices[:-1]
            
            # 1. Volatility (30-day rolling std of returns)
            volatility = np.std(returns[-30:]) * np.sqrt(252)  # Annualized
            
            # 2. Sharpe Ratio (simplified: mean return / std)
            mean_return = np.mean(returns[-30:]) * 252  # Annualized
            sharpe_ratio = mean_return / (volatility + 1e-6)
            
            # 3. Maximum Drawdown
            cumulative = np.cumprod(1 + returns)
            running_max = np.maximum.accumulate(cumulative)
            drawdown = (cumulative - running_max) / running_max
            max_drawdown = np.min(drawdown)
            
            # 4. Beta (simplified: correlation with market)
            # For demo: use volatility as proxy
            beta = volatility / 0.15  # Assuming market vol = 15%
            
            # 5. Volume Trend (recent vs average)
            volume_recent = np.mean(volumes[-7:])
            volume_avg = np.mean(volumes[-30:])
            volume_trend = (volume_recent - volume_avg) / (volume_avg + 1e-6)
            
            # 6. Price Momentum (% change over 30 days)
            price_momentum = (prices[-1] - prices[-30]) / prices[-30]
            
            features = {
                "volatility_30d": float(volatility),
                "sharpe_ratio": float(sharpe_ratio),
                "max_drawdown": float(max_drawdown),
                "beta": float(beta),
                "volume_trend": float(volume_trend),
                "price_momentum": float(price_momentum)
            }
            
            logger.info("features_calculated", symbol=data.get('symbol', 'unknown'))
            return features
            
        except Exception as e:
            logger.error("feature_calculation_failed", error=str(e))
            model_error_count.labels(
                model_type="risk_scorer",
                error_type="feature_calculation"
            ).inc()
            raise
    
    def predict(self, features: Dict[str, float]) -> Dict:
        """
        Predict risk score for given features.
        
        Args:
            features: Dictionary of risk features
            
        Returns:
            Dictionary with risk_level, risk_score, confidence, and factors
        """
        start_time = datetime.now()
        
        try:
            if self.model is None:
                raise ValueError("Model not initialized")
            
            # Convert features to array
            feature_array = np.array([
                features[name] for name in self.feature_names
            ]).reshape(1, -1)
            
            # Predict
            risk_class = self.model.predict(feature_array)[0]
            probabilities = self.model.predict_proba(feature_array)[0]
            
            # Get confidence (probability of predicted class)
            confidence = float(probabilities[risk_class])
            
            # Calculate risk score (0-100)
            # 0 = very low risk, 100 = very high risk
            risk_score = float(
                (risk_class * 33.33) +  # Base score per class
                (probabilities[2] * 33.33)  # Weighted by high-risk probability
            )
            
            # Identify key risk factors
            risk_factors = self._identify_risk_factors(features)
            
            result = {
                "risk_level": self.risk_labels[risk_class],
                "risk_score": round(risk_score, 2),
                "confidence": round(confidence, 3),
                "probabilities": {
                    "low": round(float(probabilities[0]), 3),
                    "medium": round(float(probabilities[1]), 3),
                    "high": round(float(probabilities[2]), 3)
                },
                "risk_factors": risk_factors,
                "features": features
            }
            
            # Record metrics
            duration = (datetime.now() - start_time).total_seconds()
            model_inference_duration.labels(
                model_type="risk_scorer",
                symbol="unknown"
            ).observe(duration)
            
            model_prediction_count.labels(
                model_type="risk_scorer"
            ).inc()
            
            prediction_confidence_score.labels(
                model_type="risk_scorer"
            ).observe(confidence)
            
            logger.info(
                "risk_prediction_complete",
                risk_level=result["risk_level"],
                risk_score=result["risk_score"],
                confidence=confidence
            )
            
            return result
            
        except Exception as e:
            logger.error("risk_prediction_failed", error=str(e))
            model_error_count.labels(
                model_type="risk_scorer",
                error_type="prediction"
            ).inc()
            raise
    
    def _identify_risk_factors(self, features: Dict[str, float]) -> List[str]:
        """Identify which features contribute most to risk"""
        factors = []
        
        # High volatility
        if features["volatility_30d"] > 0.4:
            factors.append("high_volatility")
        
        # Low Sharpe ratio
        if features["sharpe_ratio"] < 0:
            factors.append("negative_risk_adjusted_returns")
        
        # Large drawdown
        if features["max_drawdown"] < -0.2:
            factors.append("significant_drawdown")
        
        # High beta (market sensitive)
        if features["beta"] > 1.5:
            factors.append("high_market_sensitivity")
        
        # Negative momentum
        if features["price_momentum"] < -0.1:
            factors.append("downward_price_trend")
        
        # Volume issues
        if abs(features["volume_trend"]) > 0.5:
            factors.append("unusual_trading_volume")
        
        return factors if factors else ["no_significant_risks"]
    
    def assess_stock(self, symbol: str, historical_data: pd.DataFrame) -> Dict:
        """
        Full risk assessment for a stock.
        
        Args:
            symbol: Stock ticker symbol
            historical_data: DataFrame with price/volume history
            
        Returns:
            Complete risk assessment
        """
        try:
            # Calculate features
            features = self.calculate_features(historical_data)
            
            # Predict risk
            prediction = self.predict(features)
            
            # Add metadata
            prediction["symbol"] = symbol
            prediction["assessment_date"] = datetime.now().isoformat()
            prediction["data_points"] = len(historical_data)
            
            return prediction
            
        except Exception as e:
            logger.error(
                "stock_assessment_failed",
                symbol=symbol,
                error=str(e)
            )
            raise


# Singleton instance
_risk_scorer_instance: Optional[RiskScorer] = None


def get_risk_scorer() -> RiskScorer:
    """Get or create the risk scorer instance"""
    global _risk_scorer_instance
    if _risk_scorer_instance is None:
        _risk_scorer_instance = RiskScorer()
    return _risk_scorer_instance
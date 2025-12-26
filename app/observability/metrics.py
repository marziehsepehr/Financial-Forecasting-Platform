"""
Prometheus Metrics for Financial ML Platform
Comprehensive business and ML metrics with bounded cardinality
"""

from prometheus_client import Counter, Histogram, Gauge, Info
import structlog

logger = structlog.get_logger()


class FinancialMetrics:
    """Centralized metrics collection for financial ML platform"""
    
    def __init__(self):
        # ==================== System Metrics ====================
        
        # HTTP Request metrics
        self.request_count = Counter(
            'http_requests_total',
            'Total HTTP requests',
            ['method', 'endpoint', 'status']
        )
        
        self.request_duration = Histogram(
            'http_request_duration_seconds',
            'HTTP request latency',
            ['method', 'endpoint', 'status'],
            buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0)
        )
        
        # ==================== ML Model Metrics ====================
        
        # Model inference
        self.model_inference_duration = Histogram(
            'model_inference_duration_seconds',
            'Model inference latency',
            ['model_type', 'symbol'],
            buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0)
        )
        
        self.model_prediction_count = Counter(
            'model_prediction_count_total',
            'Total predictions made',
            ['model_type', 'symbol']
        )
        
        self.model_error_count = Counter(
            'model_error_count_total',
            'Model prediction errors',
            ['model_type', 'error_type']
        )
        
        # Model quality
        self.prediction_confidence = Histogram(
            'prediction_confidence_score',
            'Model prediction confidence (0-1)',
            ['model_type'],
            buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
        )
        
        self.prediction_accuracy = Gauge(
            'prediction_accuracy',
            'Model prediction accuracy (daily)',
            ['model_type', 'symbol']
        )
        
        # ==================== Business Metrics ====================
        
        # Price predictions
        self.price_prediction_value = Histogram(
            'price_prediction_value_usd',
            'Predicted price values',
            ['symbol'],
            buckets=(1, 10, 50, 100, 500, 1000, 5000, 10000)
        )
        
        self.price_prediction_change_percent = Histogram(
            'price_prediction_change_percent',
            'Predicted price change percentage',
            ['symbol', 'direction'],  # direction: up/down
            buckets=(-50, -20, -10, -5, -2, 0, 2, 5, 10, 20, 50)
        )
        
        # Risk scoring
        self.portfolio_risk_score = Histogram(
            'portfolio_risk_score',
            'Portfolio risk score (0-100)',
            ['risk_level'],  # low/medium/high
            buckets=(0, 20, 40, 60, 80, 100)
        )
        
        self.portfolio_value_analyzed = Histogram(
            'portfolio_value_analyzed_usd',
            'Total portfolio value analyzed',
            buckets=(1000, 10000, 50000, 100000, 500000, 1000000, 5000000)
        )
        
        # Anomaly detection
        self.anomaly_detected_count = Counter(
            'anomaly_detected_count_total',
            'Total anomalies detected',
            ['symbol', 'anomaly_type']  # price_spike, volume_spike, both
        )
        
        self.anomaly_score = Histogram(
            'anomaly_score',
            'Anomaly detection score (0-1)',
            ['symbol', 'severity'],  # low/medium/high
            buckets=(0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
        )
        
        # ==================== Data Metrics ====================
        
        # Data freshness
        self.data_age_seconds = Gauge(
            'data_age_seconds',
            'Age of data since last update',
            ['symbol', 'data_source']
        )
        
        self.data_fetch_duration = Histogram(
            'data_fetch_duration_seconds',
            'Time to fetch data from source',
            ['data_source', 'status'],
            buckets=(0.1, 0.5, 1.0, 2.0, 5.0, 10.0)
        )
        
        self.data_fetch_count = Counter(
            'data_fetch_count_total',
            'Total data fetch requests',
            ['data_source', 'status']  # success/error
        )
        
        # ==================== Feature Engineering Metrics ====================
        
        self.feature_computation_duration = Histogram(
            'feature_computation_duration_seconds',
            'Time to compute features',
            ['feature_type'],  # technical/fundamental/time
            buckets=(0.01, 0.05, 0.1, 0.5, 1.0, 2.0)
        )
        
        self.feature_drift_score = Gauge(
            'feature_drift_score',
            'Feature drift detection score',
            ['feature_name', 'symbol']
        )
        
        # ==================== Cache Metrics ====================
        
        self.cache_hit_count = Counter(
            'cache_hit_count_total',
            'Cache hits',
            ['cache_type']  # features/data/predictions
        )
        
        self.cache_miss_count = Counter(
            'cache_miss_count_total',
            'Cache misses',
            ['cache_type']
        )
        
        self.cache_hit_rate = Gauge(
            'cache_hit_rate_percent',
            'Cache hit rate percentage',
            ['cache_type']
        )
        
        # ==================== Symbol Popularity ====================
        
        self.symbol_request_count = Counter(
            'symbol_request_count_total',
            'Requests per symbol',
            ['symbol', 'endpoint']
        )
        
        self.active_symbols = Gauge(
            'active_symbols_count',
            'Number of actively traded symbols'
        )
        
        # ==================== Model Status ====================
        
        self.model_loaded = Gauge(
            'model_loaded',
            'Model loaded status (1=loaded, 0=not loaded)',
            ['model_type', 'version']
        )
        
        self.model_memory_mb = Gauge(
            'model_memory_mb',
            'Model memory usage in MB',
            ['model_type']
        )
        
        # ==================== Info Metrics ====================
        
        self.app_info = Info(
            'financial_ml_app_info',
            'Application information'
        )
        
        logger.info("metrics_initialized")
    
    def update_cache_hit_rate(self, cache_type: str):
        """Calculate and update cache hit rate"""
        try:
            hits = self.cache_hit_count.labels(cache_type=cache_type)._value.get()
            misses = self.cache_miss_count.labels(cache_type=cache_type)._value.get()
            total = hits + misses
            
            if total > 0:
                hit_rate = (hits / total) * 100
                self.cache_hit_rate.labels(cache_type=cache_type).set(hit_rate)
        except Exception as e:
            logger.warning(f"Failed to update cache hit rate: {e}")


# Global metrics instance
metrics = FinancialMetrics()


def setup_metrics():
    """Initialize metrics with app info"""
    from app.config import get_settings
    settings = get_settings()
    
    metrics.app_info.info({
        'version': settings.version,
        'environment': settings.environment,
        'service_name': settings.service_name
    })
    
    logger.info("metrics_setup_complete")

"""
Configuration management using Pydantic Settings
Follows 12-Factor App principles
"""

from pydantic_settings import BaseSettings
from pydantic import Field, validator
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Service Info
    service_name: str = Field(default="financial-ml-platform")
    environment: str = Field(default="development")
    version: str = Field(default="1.0.0")
    
    # Server
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    debug: bool = Field(default=False)
    
    # Logging
    log_level: str = Field(default="INFO")
    log_format: str = Field(default="json")
    
    # Observability
    enable_metrics: bool = Field(default=True)
    enable_tracing: bool = Field(default=True)
    
    # Tracing
    jaeger_endpoint: Optional[str] = Field(default=None)
    
    # VictoriaMetrics
    victoria_metrics_url: str = Field(default="http://victoriametrics:8428")
    
    # Data Sources
    yahoo_finance_enabled: bool = Field(default=True)
    alpha_vantage_api_key: Optional[str] = Field(default=None)
    
    # Cache
    cache_enabled: bool = Field(default=True)
    cache_ttl_seconds: int = Field(default=300)  # 5 minutes
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(default=60)
    
    # Model Settings
    models_path: str = Field(default="/app/models")
    default_prediction_days: int = Field(default=1)
    max_prediction_days: int = Field(default=30)
    
    # Feature Engineering
    technical_indicators_window: int = Field(default=20)
    
    @validator('environment')
    def validate_environment(cls, v):
        allowed = ['development', 'staging', 'production']
        if v not in allowed:
            raise ValueError(f'environment must be one of {allowed}')
        return v
    
    @validator('log_level')
    def validate_log_level(cls, v):
        allowed = ['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL']
        if v.upper() not in allowed:
            raise ValueError(f'log_level must be one of {allowed}')
        return v.upper()
    
    class Config:
        env_file = '.env'
        env_file_encoding = 'utf-8'
        case_sensitive = False


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get settings singleton"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings

"""
Performance configuration and optimization settings
"""
import os
from typing import Dict, Any

class PerformanceConfig:
    """Performance optimization configuration"""
    
    # Cache settings
    CACHE_TTL = int(os.getenv('CACHE_TTL', 300))  # 5 minutes default
    PREDICTION_CACHE_TTL = int(os.getenv('PREDICTION_CACHE_TTL', 60))  # 1 minute default
    DISK_CACHE_ENABLED = os.getenv('DISK_CACHE_ENABLED', 'true').lower() == 'true'
    
    # Threading settings
    MAX_WORKERS = int(os.getenv('MAX_WORKERS', 4))
    
    # ML Model settings
    MODEL_CACHE_SIZE = int(os.getenv('MODEL_CACHE_SIZE', 10))
    FEATURE_CACHE_SIZE = int(os.getenv('FEATURE_CACHE_SIZE', 128))
    
    # Data processing settings
    MAX_DATA_POINTS = int(os.getenv('MAX_DATA_POINTS', 500))  # Limit data for performance
    CHART_DATA_LIMIT = int(os.getenv('CHART_DATA_LIMIT', 60))  # Last 60 days for charts
    
    # API settings
    REQUEST_TIMEOUT = int(os.getenv('REQUEST_TIMEOUT', 30))
    YAHOO_FINANCE_TIMEOUT = int(os.getenv('YAHOO_FINANCE_TIMEOUT', 10))
    
    # Memory optimization
    USE_FLOAT32 = os.getenv('USE_FLOAT32', 'true').lower() == 'true'
    OPTIMIZE_MEMORY = os.getenv('OPTIMIZE_MEMORY', 'true').lower() == 'true'
    
    @classmethod
    def get_ml_config(cls) -> Dict[str, Any]:
        """Get optimized ML model configuration"""
        return {
            'random_forest': {
                'n_estimators': 50,  # Reduced for speed
                'max_depth': 8,
                'n_jobs': -1,
                'random_state': 42
            },
            'xgboost': {
                'n_estimators': 50,
                'max_depth': 4,
                'learning_rate': 0.2,
                'n_jobs': -1,
                'random_state': 42,
                'verbosity': 0
            },
            'linear_regression': {
                'n_jobs': -1
            }
        }
    
    @classmethod
    def get_cache_config(cls) -> Dict[str, Any]:
        """Get cache configuration"""
        return {
            'cache_ttl': cls.CACHE_TTL,
            'prediction_cache_ttl': cls.PREDICTION_CACHE_TTL,
            'disk_cache_enabled': cls.DISK_CACHE_ENABLED,
            'model_cache_size': cls.MODEL_CACHE_SIZE,
            'feature_cache_size': cls.FEATURE_CACHE_SIZE
        }
    
    @classmethod
    def get_data_config(cls) -> Dict[str, Any]:
        """Get data processing configuration"""
        return {
            'max_data_points': cls.MAX_DATA_POINTS,
            'chart_data_limit': cls.CHART_DATA_LIMIT,
            'use_float32': cls.USE_FLOAT32,
            'optimize_memory': cls.OPTIMIZE_MEMORY
        }
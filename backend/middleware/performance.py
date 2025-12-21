"""
Performance monitoring middleware
"""
import time
import logging
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import psutil
import os

logger = logging.getLogger(__name__)

class PerformanceMiddleware(BaseHTTPMiddleware):
    """Middleware to monitor API performance"""
    
    def __init__(self, app, log_slow_requests: bool = True, slow_threshold: float = 1.0):
        super().__init__(app)
        self.log_slow_requests = log_slow_requests
        self.slow_threshold = slow_threshold
        self.request_count = 0
        self.total_time = 0.0
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Get memory usage before request
        process = psutil.Process(os.getpid())
        memory_before = process.memory_info().rss / 1024 / 1024  # MB
        
        # Process request
        response = await call_next(request)
        
        # Calculate metrics
        process_time = time.time() - start_time
        memory_after = process.memory_info().rss / 1024 / 1024  # MB
        memory_delta = memory_after - memory_before
        
        # Update counters
        self.request_count += 1
        self.total_time += process_time
        
        # Add performance headers
        response.headers["X-Process-Time"] = str(round(process_time, 3))
        response.headers["X-Memory-Usage"] = str(round(memory_after, 2))
        response.headers["X-Memory-Delta"] = str(round(memory_delta, 2))
        
        # Log performance metrics
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Time: {process_time:.3f}s, "
            f"Memory: {memory_after:.1f}MB ({memory_delta:+.1f}MB), "
            f"Status: {response.status_code}"
        )
        
        # Log slow requests
        if self.log_slow_requests and process_time > self.slow_threshold:
            logger.warning(
                f"SLOW REQUEST: {request.method} {request.url.path} - "
                f"Time: {process_time:.3f}s (threshold: {self.slow_threshold}s)"
            )
        
        return response
    
    def get_stats(self) -> dict:
        """Get performance statistics"""
        avg_time = self.total_time / self.request_count if self.request_count > 0 else 0
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        return {
            "total_requests": self.request_count,
            "total_time": round(self.total_time, 3),
            "average_time": round(avg_time, 3),
            "memory_usage_mb": round(memory_info.rss / 1024 / 1024, 2),
            "cpu_percent": process.cpu_percent(),
            "threads": process.num_threads()
        }
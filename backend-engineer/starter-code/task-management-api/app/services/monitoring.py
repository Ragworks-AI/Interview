"""
Performance monitoring and benchmarking utilities.
"""
import time
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from functools import wraps

import structlog

from app.services.cache import cache_service

logger = structlog.get_logger(__name__)


class PerformanceMonitor:
    """Performance monitoring service."""
    
    def __init__(self):
        """Initialize performance monitor."""
        self.metrics: Dict[str, List[float]] = {}
    
    async def record_request_time(self, endpoint: str, duration: float) -> None:
        """
        Record request processing time.
        
        Args:
            endpoint: API endpoint name
            duration: Processing duration in seconds
        """
        # Store in memory for immediate access
        if endpoint not in self.metrics:
            self.metrics[endpoint] = []
        
        self.metrics[endpoint].append(duration)
        
        # Keep only last 1000 measurements per endpoint
        if len(self.metrics[endpoint]) > 1000:
            self.metrics[endpoint] = self.metrics[endpoint][-1000:]
        
        # Cache recent metrics
        await cache_service.set(
            f"perf_metrics:{endpoint}", 
            {
                "count": len(self.metrics[endpoint]),
                "avg": sum(self.metrics[endpoint]) / len(self.metrics[endpoint]),
                "min": min(self.metrics[endpoint]),
                "max": max(self.metrics[endpoint]),
                "last_updated": datetime.utcnow().isoformat()
            },
            expire=300  # 5 minutes
        )
    
    async def get_endpoint_stats(self, endpoint: str) -> Optional[Dict]:
        """
        Get performance statistics for an endpoint.
        
        Args:
            endpoint: API endpoint name
            
        Returns:
            Performance statistics or None
        """
        # Try cache first
        cached = await cache_service.get(f"perf_metrics:{endpoint}")
        if cached:
            return cached
        
        # Fall back to in-memory data
        if endpoint in self.metrics and self.metrics[endpoint]:
            times = self.metrics[endpoint]
            return {
                "count": len(times),
                "avg": sum(times) / len(times),
                "min": min(times),
                "max": max(times),
                "last_updated": datetime.utcnow().isoformat()
            }
        
        return None
    
    async def get_all_stats(self) -> Dict[str, Dict]:
        """
        Get performance statistics for all endpoints.
        
        Returns:
            Dictionary of endpoint statistics
        """
        stats = {}
        for endpoint in self.metrics.keys():
            endpoint_stats = await self.get_endpoint_stats(endpoint)
            if endpoint_stats:
                stats[endpoint] = endpoint_stats
        
        return stats
    
    def clear_metrics(self) -> None:
        """Clear all metrics."""
        self.metrics.clear()


def benchmark(func_name: Optional[str] = None):
    """
    Decorator to benchmark function execution time.
    
    Args:
        func_name: Optional custom name for the function
    """
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            name = func_name or f"{func.__module__}.{func.__name__}"
            start_time = time.perf_counter()
            
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration = time.perf_counter() - start_time
                await performance_monitor.record_request_time(name, duration)
                
                logger.info(
                    "Function execution timed",
                    function=name,
                    duration=f"{duration:.4f}s"
                )
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            name = func_name or f"{func.__module__}.{func.__name__}"
            start_time = time.perf_counter()
            
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                duration = time.perf_counter() - start_time
                # For sync functions, we can't use async cache
                logger.info(
                    "Function execution timed",
                    function=name,
                    duration=f"{duration:.4f}s"
                )
        
        # Return appropriate wrapper based on function type
        if hasattr(func, '__code__') and 'await' in func.__code__.co_names:
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator


class DatabaseQueryMonitor:
    """Monitor database query performance."""
    
    def __init__(self):
        """Initialize query monitor."""
        self.slow_queries: List[Dict] = []
        self.slow_query_threshold = 1.0  # 1 second
    
    async def log_query(self, query: str, duration: float, params: Optional[Dict] = None) -> None:
        """
        Log database query performance.
        
        Args:
            query: SQL query string
            duration: Query execution time in seconds
            params: Query parameters
        """
        if duration > self.slow_query_threshold:
            slow_query = {
                "query": query,
                "duration": duration,
                "params": params,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.slow_queries.append(slow_query)
            
            # Keep only last 100 slow queries
            if len(self.slow_queries) > 100:
                self.slow_queries = self.slow_queries[-100:]
            
            logger.warning(
                "Slow database query detected",
                query=query[:200],  # Truncate long queries
                duration=f"{duration:.4f}s"
            )
    
    def get_slow_queries(self) -> List[Dict]:
        """Get list of slow queries."""
        return self.slow_queries.copy()
    
    def clear_slow_queries(self) -> None:
        """Clear slow queries log."""
        self.slow_queries.clear()


# Global instances
performance_monitor = PerformanceMonitor()
query_monitor = DatabaseQueryMonitor()

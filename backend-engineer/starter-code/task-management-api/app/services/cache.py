"""
Caching service using Redis.
"""
import json
import pickle
from typing import Any, Optional
from datetime import timedelta

import redis
import structlog

from app.config import settings

logger = structlog.get_logger(__name__)


class CacheService:
    """Redis caching service."""
    
    def __init__(self):
        """Initialize Redis connection."""
        try:
            self.redis = redis.from_url(
                settings.REDIS_URL,
                decode_responses=False,  # We'll handle encoding manually
                retry_on_timeout=True,
                health_check_interval=30
            )
            # Test connection
            self.redis.ping()
            logger.info("Redis connection established", url=settings.REDIS_URL)
        except Exception as e:
            logger.warning("Redis connection failed, caching disabled", error=str(e))
            self.redis = None
    
    def _get_key(self, key: str) -> str:
        """Get prefixed cache key."""
        return f"task_management:{key}"
    
    async def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None
        """
        if not self.redis:
            return None
        
        try:
            cached = self.redis.get(self._get_key(key))
            if cached:
                return pickle.loads(cached)
        except Exception as e:
            logger.warning("Cache get failed", key=key, error=str(e))
        
        return None
    
    async def set(
        self, 
        key: str, 
        value: Any, 
        expire: Optional[int] = None
    ) -> bool:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            expire: Expiration in seconds
            
        Returns:
            True if successful, False otherwise
        """
        if not self.redis:
            return False
        
        try:
            serialized = pickle.dumps(value)
            if expire:
                return self.redis.setex(self._get_key(key), expire, serialized)
            else:
                return self.redis.set(self._get_key(key), serialized)
        except Exception as e:
            logger.warning("Cache set failed", key=key, error=str(e))
            return False
    
    async def delete(self, key: str) -> bool:
        """
        Delete value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            True if successful, False otherwise
        """
        if not self.redis:
            return False
        
        try:
            return bool(self.redis.delete(self._get_key(key)))
        except Exception as e:
            logger.warning("Cache delete failed", key=key, error=str(e))
            return False
    
    async def delete_pattern(self, pattern: str) -> int:
        """
        Delete keys matching pattern.
        
        Args:
            pattern: Key pattern (supports wildcards)
            
        Returns:
            Number of keys deleted
        """
        if not self.redis:
            return 0
        
        try:
            keys = self.redis.keys(self._get_key(pattern))
            if keys:
                return self.redis.delete(*keys)
            return 0
        except Exception as e:
            logger.warning("Cache pattern delete failed", pattern=pattern, error=str(e))
            return 0
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """
        Increment counter in cache.
        
        Args:
            key: Cache key
            amount: Amount to increment
            
        Returns:
            New value or None if failed
        """
        if not self.redis:
            return None
        
        try:
            return self.redis.incr(self._get_key(key), amount)
        except Exception as e:
            logger.warning("Cache increment failed", key=key, error=str(e))
            return None
    
    def is_available(self) -> bool:
        """Check if cache is available."""
        return self.redis is not None


# Global cache service instance
cache_service = CacheService()

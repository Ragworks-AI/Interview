import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool, StaticPool
from app.models import Base
from typing import AsyncGenerator
import asyncio
import time

# Database configuration
DATABASE_URL = os.getenv(
    "DATABASE_URL", 
    "postgresql://postgres:password@localhost:5434/ecommerce_perf"
)

ASYNC_DATABASE_URL = os.getenv(
    "ASYNC_DATABASE_URL",
    "postgresql+asyncpg://postgres:password@localhost:5434/ecommerce_perf"
)

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6381")

# Intentionally SLOW connection pool settings (for baseline)
SLOW_ENGINE_CONFIG = {
    "pool_size": 1,  # Very small pool - creates contention
    "max_overflow": 2,  # Limited overflow
    "pool_timeout": 30,
    "pool_recycle": -1,  # No recycling
    "poolclass": QueuePool,
    "echo": True,  # Log all SQL for analysis
}

# OPTIMIZED connection pool settings 
OPTIMIZED_ENGINE_CONFIG = {
    "pool_size": 20,  # Larger pool
    "max_overflow": 80,  # Higher overflow for high concurrency
    "pool_timeout": 30,
    "pool_recycle": 3600,  # Recycle connections hourly
    "pool_pre_ping": True,  # Health checks to handle dropped connections
    "poolclass": QueuePool,
    "echo": False,  # No logging in optimized mode
}

# ASYNC OPTIMIZED connection pool settings
ASYNC_OPTIMIZED_ENGINE_CONFIG = {
    "pool_size": 25,  # Async pool
    "max_overflow": 100,  # High async overflow
    "pool_timeout": 30,
    "pool_recycle": 3600,
    "pool_pre_ping": True,
    "echo": False,
}

# Create engines
slow_engine = create_engine(DATABASE_URL, **SLOW_ENGINE_CONFIG)
slow_async_engine = create_async_engine(ASYNC_DATABASE_URL, **SLOW_ENGINE_CONFIG)

optimized_engine = create_engine(DATABASE_URL, **OPTIMIZED_ENGINE_CONFIG)
optimized_async_engine = create_async_engine(ASYNC_DATABASE_URL, **ASYNC_OPTIMIZED_ENGINE_CONFIG)

# Session makers
SlowSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=slow_engine)
OptimizedSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=optimized_engine)

SlowAsyncSessionLocal = sessionmaker(
    slow_async_engine, class_=AsyncSession, expire_on_commit=False
)
OptimizedAsyncSessionLocal = sessionmaker(
    optimized_async_engine, class_=AsyncSession, expire_on_commit=False
)

# Database connection helpers
def get_slow_db() -> Session:
    """Get slow database session for baseline testing"""
    db = SlowSessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_optimized_db() -> Session:
    """Get optimized database session"""
    db = OptimizedSessionLocal()
    try:
        yield db
    finally:
        db.close()

async def get_slow_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Get slow async database session for baseline testing"""
    async with SlowAsyncSessionLocal() as session:
        yield session

async def get_optimized_async_db() -> AsyncGenerator[AsyncSession, None]:
    """Get optimized async database session"""
    async with OptimizedAsyncSessionLocal() as session:
        yield session

def create_tables():
    """Create all tables"""
    Base.metadata.create_all(bind=optimized_engine)

def get_db_stats(engine):
    """Get database connection pool statistics"""
    pool = engine.pool
    return {
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(), 
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
        "total_connections": pool.size() + pool.overflow()
    }

class DatabaseProfiler:
    """Database query profiler for performance analysis"""
    
    def __init__(self, engine):
        self.engine = engine
        
    def get_slow_queries(self, min_duration_ms: int = 100):
        """Get slow queries from pg_stat_statements"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT 
                    query,
                    calls,
                    total_exec_time,
                    mean_exec_time,
                    rows,
                    100.0 * shared_blks_hit / nullif(shared_blks_hit + shared_blks_read, 0) AS hit_percent
                FROM pg_stat_statements 
                WHERE mean_exec_time > :min_duration
                ORDER BY total_exec_time DESC
                LIMIT 20;
            """), {"min_duration": min_duration_ms})
            
            return [dict(row._mapping) for row in result]
    
    def get_table_sizes(self):
        """Get table sizes for optimization analysis"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT 
                    schemaname,
                    tablename,
                    attname,
                    n_distinct,
                    correlation
                FROM pg_stats 
                WHERE schemaname = 'public'
                ORDER BY tablename, attname;
            """))
            
            return [dict(row._mapping) for row in result]
    
    def get_index_usage(self):
        """Analyze index usage statistics"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT 
                    schemaname,
                    tablename,
                    indexname,
                    idx_tup_read,
                    idx_tup_fetch,
                    idx_scan
                FROM pg_stat_user_indexes 
                ORDER BY idx_scan DESC;
            """))
            
            return [dict(row._mapping) for row in result]

# Redis connection for caching
try:
    import redis.asyncio as redis
    redis_client = redis.from_url(REDIS_URL)
except ImportError:
    redis_client = None

class QueryTimer:
    """Context manager for timing database queries"""
    
    def __init__(self, query_name: str):
        self.query_name = query_name
        self.start_time = None
        self.end_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.end_time = time.time()
        duration_ms = (self.end_time - self.start_time) * 1000
        print(f"🐌 QUERY: {self.query_name} took {duration_ms:.2f}ms")
    
    @property
    def duration_ms(self):
        if self.end_time and self.start_time:
            return (self.end_time - self.start_time) * 1000
        return 0

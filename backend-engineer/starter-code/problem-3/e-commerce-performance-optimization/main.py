"""
E-Commerce Performance Optimization API

This FastAPI application demonstrates systematic performance optimization techniques:
1. Baseline slow endpoints with common performance problems
2. Optimized endpoints with improvements applied  
3. Performance monitoring and profiling tools
4. Comprehensive benchmarking and testing

Run with: uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

import os
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
import structlog
import psutil

# Import our API routers
from app.api.baseline import router as baseline_router
from app.api.optimized import router as optimized_router

# Import database and utilities
from app.database import (
    create_tables, get_db_stats, slow_engine, optimized_engine,
    DatabaseProfiler, QueryTimer
)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    logger.info("🚀 Starting E-Commerce Performance Optimization API")
    
    # Create database tables if they don't exist
    try:
        create_tables()
        logger.info("📊 Database tables initialized")
    except Exception as e:
        logger.warning("⚠️ Could not initialize database tables", error=str(e))
    
    # Initialize performance monitoring
    app.state.database_profiler = DatabaseProfiler(optimized_engine)
    app.state.start_time = time.time()
    
    logger.info("✅ Application startup complete")
    yield
    
    logger.info("🛑 Shutting down application")

# Create FastAPI application
app = FastAPI(
    title="E-Commerce Performance Optimization API",
    description="""
    ## 🚀 Performance Optimization Demonstration
    
    This API demonstrates systematic performance optimization techniques for e-commerce systems.
    
    ### 🐌 Baseline Endpoints (Slow)
    - **Product Search**: `/api/v1/baseline/products/search` - N+1 queries, no indexes
    - **Product Analytics**: `/api/v1/baseline/products/{id}/analytics` - Heavy aggregations
    - **User Orders**: `/api/v1/baseline/orders/user/{id}` - Missing indexes, no pagination
    - **Dashboard Summary**: `/api/v1/baseline/dashboard/summary` - Multiple expensive queries
    
    ### ⚡ Optimized Endpoints (Fast) 
    - Coming soon...
    
    ### 📈 Performance Monitoring
    - **System Stats**: `/system/stats` - CPU, memory, database pool stats
    - **Database Analysis**: `/system/database-analysis` - Slow queries, index usage
    - **Performance Comparison**: `/system/compare` - Baseline vs optimized metrics
    """,
    version="1.0.0",
    lifespan=lifespan
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware, minimum_size=1000)

# Performance monitoring middleware
@app.middleware("http")
async def performance_monitoring_middleware(request: Request, call_next):
    """Monitor request performance"""
    start_time = time.time()
    start_cpu = psutil.cpu_percent()
    process = psutil.Process()
    start_memory = process.memory_info().rss
    
    # Process request
    response = await call_next(request)
    
    # Calculate metrics
    end_time = time.time()
    end_cpu = psutil.cpu_percent()
    end_memory = process.memory_info().rss
    
    duration_ms = (end_time - start_time) * 1000
    memory_delta = end_memory - start_memory
    
    # Add performance headers
    response.headers["X-Response-Time"] = f"{duration_ms:.2f}ms"
    response.headers["X-Memory-Delta"] = f"{memory_delta}B"
    response.headers["X-CPU-Usage"] = f"{end_cpu}%"
    
    # Log slow requests
    if duration_ms > 1000:  # Log requests slower than 1 second
        logger.warning(
            "🐌 Slow request detected",
            path=request.url.path,
            method=request.method,
            duration_ms=duration_ms,
            memory_delta=memory_delta,
            cpu_usage=end_cpu
        )
    
    return response

# Include API routers
app.include_router(baseline_router)
app.include_router(optimized_router)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": "E-Commerce Performance Optimization API",
        "version": "1.0.0",
        "status": "running",
        "description": "Demonstration of systematic API performance optimization",
        "endpoints": {
            "baseline_slow": "/api/v1/baseline/*",
            "optimized_fast": "/api/v1/optimized/* (coming soon)",
            "monitoring": "/system/*",
            "docs": "/docs"
        },
        "optimization_targets": [
            "10x+ improvement in response times",
            "90%+ reduction in database query time", 
            "80%+ reduction in memory usage",
            "5x+ increase in throughput"
        ]
    }

@app.get("/system/stats")
async def get_system_stats():
    """Get current system performance statistics"""
    process = psutil.Process()
    
    # System stats
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Application stats
    app_memory = process.memory_info()
    app_cpu = process.cpu_percent()
    uptime = time.time() - app.state.start_time
    
    # Database pool stats
    slow_pool_stats = get_db_stats(slow_engine)
    optimized_pool_stats = get_db_stats(optimized_engine)
    
    return {
        "timestamp": time.time(),
        "uptime_seconds": uptime,
        "system": {
            "cpu_percent": cpu_percent,
            "memory": {
                "total": memory.total,
                "available": memory.available,
                "percent": memory.percent,
                "used": memory.used
            },
            "disk": {
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": (disk.used / disk.total) * 100
            }
        },
        "application": {
            "memory_rss": app_memory.rss,
            "memory_vms": app_memory.vms,
            "cpu_percent": app_cpu,
            "threads": process.num_threads()
        },
        "database_pools": {
            "slow_engine": slow_pool_stats,
            "optimized_engine": optimized_pool_stats
        }
    }

@app.get("/system/database-analysis")
async def get_database_analysis():
    """Analyze database performance"""
    try:
        profiler = app.state.database_profiler
        
        slow_queries = profiler.get_slow_queries(min_duration_ms=100)
        table_sizes = profiler.get_table_sizes()
        index_usage = profiler.get_index_usage()
        
        return {
            "analysis_timestamp": time.time(),
            "slow_queries": slow_queries,
            "table_statistics": table_sizes,
            "index_usage": index_usage,
            "recommendations": [
                "Add indexes on frequently queried columns",
                "Consider query optimization for slow queries",
                "Review unused indexes for removal",
                "Analyze table statistics for query planning"
            ]
        }
    except Exception as e:
        logger.error("Failed to get database analysis", error=str(e))
        return {
            "error": "Database analysis unavailable",
            "message": str(e),
            "note": "Make sure PostgreSQL is running and pg_stat_statements is enabled"
        }

@app.get("/system/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "version": "1.0.0",
        "database_pools": {
            "slow_engine": get_db_stats(slow_engine),
            "optimized_engine": get_db_stats(optimized_engine)
        }
    }

@app.get("/system/compare")
async def performance_comparison():
    """Compare baseline vs optimized performance metrics"""
    return {
        "comparison": "baseline_vs_optimized",
        "note": "Optimized endpoints coming soon!",
        "baseline_issues": [
            "N+1 query problems",
            "Missing database indexes",
            "No result caching", 
            "Poor connection pooling",
            "Sequential operations",
            "No pagination"
        ],
        "optimization_techniques": [
            "Strategic database indexing",
            "Eager loading with joins",
            "Redis distributed caching",
            "Connection pool optimization",
            "Async/await patterns",
            "Result pagination",
            "Query result caching"
        ],
        "expected_improvements": {
            "response_time": "10x faster",
            "database_queries": "90% reduction", 
            "memory_usage": "80% reduction",
            "throughput": "5x increase"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

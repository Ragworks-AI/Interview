# 🚀 E-Commerce Performance Optimization - Testing Guide

## 🎯 Project Overview

**Problem 3** demonstrates systematic API performance optimization using a realistic e-commerce domain. We've created intentionally slow baseline endpoints and will optimize them to achieve significant performance improvements.

## 📋 Current Status: READY FOR BASELINE TESTING! ✅

### ✅ **What's Completed:**
- **Infrastructure**: Docker Compose with PostgreSQL, Redis, monitoring tools
- **Database**: Large e-commerce dataset (100K products, 500K orders, 5M product views)
- **Baseline API**: Intentionally slow endpoints with common performance problems
- **Monitoring**: Performance profiling, system stats, database analysis
- **Benchmarking**: Automated performance testing scripts

### 🏗️ **What's Next:**
1. Start the infrastructure and populate database
2. Run baseline performance benchmarks  
3. Create optimized endpoints with improvements
4. Compare before/after performance metrics

## 🚀 Quick Start Guide

### 1. Start Infrastructure
```bash
cd e-commerce-performance-optimization

# Start PostgreSQL, Redis, and monitoring services
# Note: Make sure Docker is running first
docker-compose up -d

# Wait for database to initialize (this may take 5-10 minutes for data generation)
docker-compose logs postgres -f
```

### 2. Install Dependencies & Start API
```bash
# Install Python dependencies
pip install -r requirements.txt

# Start the FastAPI server
python main.py

# The API will be available at: http://localhost:8000
```

### 3. Verify Setup
```bash
# Test API is running
curl http://localhost:8000/

# Check system stats
curl http://localhost:8000/system/stats

# View API documentation
# Open: http://localhost:8000/docs
```

### 4. Run Baseline Benchmarks
```bash
# Run performance benchmarks against slow endpoints
python benchmarks/run_baseline_benchmarks.py

# View results
cat benchmark_results.json
```

## 🐌 Baseline Endpoints (Intentionally Slow)

These endpoints demonstrate common performance problems:

### Product Search API
- **URL**: `/api/v1/baseline/products/search?query=laptop&sort_by=price`
- **Problems**: N+1 queries, full table scans, no pagination, no caching
- **Expected**: 2-5 second response times

### Product Analytics API  
- **URL**: `/api/v1/baseline/products/1/analytics?days=30`
- **Problems**: Heavy aggregations, missing indexes, expensive calculations
- **Expected**: 5-10 second response times

### User Orders API
- **URL**: `/api/v1/baseline/orders/user/1`
- **Problems**: N+1 queries for order items, no eager loading
- **Expected**: 1-3 second response times

### Dashboard Summary API
- **URL**: `/api/v1/baseline/dashboard/summary?days=7`
- **Problems**: Multiple expensive queries, no result caching
- **Expected**: 3-8 second response times

## 📊 Performance Monitoring URLs

| Service | URL | Purpose |
|---------|-----|---------|
| **API Docs** | http://localhost:8000/docs | Interactive API documentation |
| **System Stats** | http://localhost:8000/system/stats | CPU, memory, database pools |
| **Database Analysis** | http://localhost:8000/system/database-analysis | Slow queries, index usage |
| **Health Check** | http://localhost:8000/system/health | Service health status |

## 🛠️ Infrastructure URLs  

| Service | URL | Credentials |
|---------|-----|-------------|
| **Database Admin** | http://localhost:8082 | Server: postgres, User: postgres, Pass: password |
| **Prometheus** | http://localhost:9092 | Metrics collection |
| **Grafana** | http://localhost:3002 | admin/admin |
| **PgBouncer** | localhost:5435 | Connection pooling demo |

## 🧪 Sample API Tests

### Test Product Search Performance
```bash
# Test slow product search
time curl "http://localhost:8000/api/v1/baseline/products/search?query=Apple&sort_by=price"

# Test with different parameters
time curl "http://localhost:8000/api/v1/baseline/products/search?brand=Nike&category=Sports"
```

### Test Analytics Performance
```bash
# Test slow analytics endpoint
time curl "http://localhost:8000/api/v1/baseline/products/1/analytics?days=30"

# Test dashboard summary
time curl "http://localhost:8000/api/v1/baseline/dashboard/summary?days=7"
```

### Monitor System Resources
```bash
# Watch system stats during load
while true; do
  curl -s http://localhost:8000/system/stats | jq '.system.cpu_percent, .database_pools.slow_engine.checked_out'
  sleep 2
done
```

## 📈 Expected Baseline Performance

Based on the intentionally slow design:

| Endpoint | Expected Response Time | Main Issues |
|----------|----------------------|-------------|
| Product Search | 2-5 seconds | N+1 queries, full scans |
| Product Analytics | 5-10 seconds | Heavy aggregations |
| User Orders | 1-3 seconds | N+1 queries |
| Dashboard Summary | 3-8 seconds | Multiple expensive queries |

## 🎯 Optimization Targets

After implementing optimizations, we aim for:

- **Response Time**: 90%+ reduction (from 5s to <500ms)
- **Database Queries**: 95%+ reduction in execution time  
- **Memory Usage**: 80%+ reduction
- **Throughput**: 5x+ increase in requests/second
- **Cache Hit Rate**: 85%+ for frequently accessed data

## 🔧 Development Commands

```bash
# View database data
docker exec -it e-commerce-performance-optimization_postgres_1 psql -U postgres -d ecommerce_perf

# Check database size and row counts
docker exec -it e-commerce-performance-optimization_postgres_1 psql -U postgres -d ecommerce_perf -c "
SELECT 
  schemaname,
  tablename, 
  n_tup_ins as inserts,
  n_tup_upd as updates,
  n_tup_del as deletes,
  n_live_tup as live_rows
FROM pg_stat_user_tables 
ORDER BY n_live_tup DESC;"

# Monitor slow queries
docker exec -it e-commerce-performance-optimization_postgres_1 psql -U postgres -d ecommerce_perf -c "
SELECT query, calls, total_exec_time, mean_exec_time 
FROM pg_stat_statements 
ORDER BY total_exec_time DESC 
LIMIT 10;"

# Restart API server for code changes
# Ctrl+C then: python main.py

# Rebuild containers after infrastructure changes
docker-compose build
docker-compose up -d
```

## 🚀 Next Phase: Optimization

Once baseline benchmarks are complete, we'll implement:

1. **Database Optimizations**
   - Strategic indexes on frequently queried columns
   - Query optimization and efficient joins
   - Connection pool tuning

2. **Caching Strategies**  
   - Redis distributed caching
   - In-memory result caching
   - Cache invalidation patterns

3. **Async Optimizations**
   - Async database operations
   - Background task processing
   - Concurrent request handling

4. **Advanced Techniques**
   - Database read replicas
   - Response streaming
   - Query result pagination

## 📝 Notes

- **Database Initialization**: First startup takes 5-10 minutes to generate test data
- **Memory Usage**: The test dataset requires ~2GB RAM
- **Docker Required**: Infrastructure services run in Docker containers
- **Port Usage**: Ensure ports 8000, 5434, 6381, 9092, 3002, 8082 are available

## 🆘 Troubleshooting

**API not responding?**
- Check `python main.py` is running
- Verify http://localhost:8000/ returns JSON response

**Database connection errors?**
- Wait for PostgreSQL initialization to complete
- Check `docker-compose logs postgres` for errors

**Slow performance?**
- This is expected! We're testing intentionally slow endpoints
- Use benchmarking tools to measure actual performance

Ready to optimize some APIs! 🚀

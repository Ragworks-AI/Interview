# 🚀 E-Commerce Microservices Testing Guide

## 🌟 Current Status: ALL SERVICES RUNNING! ✅

All microservices are up and running successfully. You can now test the complete architecture.

## 🔗 Service URLs

| Service | URL | Status |
|---------|-----|--------|
| **API Gateway** | http://localhost:8000 | ✅ Running |
| **User Service** | http://localhost:8001 | ✅ Running |
| **Product Service** | http://localhost:8002 | ✅ Running |
| **Order Service** | http://localhost:8003 | ✅ Running |

## 🛠️ Infrastructure URLs

| Service | URL | Credentials |
|---------|-----|-------------|
| **Database Admin (Adminer)** | http://localhost:8080 | Server: postgres, User: postgres, Pass: password |
| **RabbitMQ Management** | http://localhost:15672 | guest/guest |
| **Prometheus Metrics** | http://localhost:9090 | No auth |
| **Grafana Dashboards** | http://localhost:3000 | admin/admin |

## 🧪 Quick Tests

### 1. Service Status Check
```bash
# Test all services are responding
curl http://localhost:8000/  # API Gateway
curl http://localhost:8001/  # User Service
curl http://localhost:8002/  # Product Service
curl http://localhost:8003/  # Order Service
```

### 2. Health Checks
```bash
curl http://localhost:8000/health | jq .
curl http://localhost:8001/health | jq .
curl http://localhost:8002/health | jq .
curl http://localhost:8003/health | jq .
```

### 3. API Gateway Routing Test
The API Gateway routes requests to backend services:
```bash
# These should route through the gateway to respective services
curl http://localhost:8000/api/v1/users/
curl http://localhost:8000/api/v1/products/
curl http://localhost:8000/api/v1/orders/
```

## 🎯 Ready for Testing!

The complete microservices architecture is now running and ready for testing. You can:
1. Test individual services directly
2. Test through the API Gateway  
3. Monitor with Prometheus/Grafana
4. Manage databases with Adminer
5. View message queues in RabbitMQ

Happy testing! 🚀


-------

RESULTS


~  int/Interview/backend-engineer/starter-code/problem-2/e-commerce-microservices/test_api.sh
🚀 E-Commerce Microservices API Test Suite
===========================================

📊 Service Status Check
----------------------
API Gateway:
{
  "service": "E-Commerce API Gateway",
  "version": "1.0.0",
  "status": "running",
  "services": {
    "user-service": "http://user-service:8001",
    "product-service": "http://product-service:8002",
    "order-service": "http://order-service:8003"
  }
}

User Service:
{
  "service": "user-service",
  "status": "running",
  "version": "1.0.0"
}

Product Service:
{
  "service": "product-service",
  "status": "running",
  "version": "1.0.0"
}

Order Service:
{
  "service": "order-service",
  "status": "running",
  "version": "1.0.0"
}

🏥 Health Checks
----------------
API Gateway Health:
jq: error (at <stdin>:0): Cannot index string with string "name"

User Service Health:
jq: error (at <stdin>:0): Cannot index string with string "name"

🔍 Available Endpoints
---------------------
API Gateway (Main Entry Point):
  • GET  http://localhost:8000/
  • GET  http://localhost:8000/health
  • GET  http://localhost:8000/metrics

User Service Direct Access:
  • GET  http://localhost:8001/
  • GET  http://localhost:8001/health
  • GET  http://localhost:8001/metrics
  • POST http://localhost:8001/auth/register
  • POST http://localhost:8001/auth/login
  • GET  http://localhost:8001/users/me

Product Service Direct Access:
  • GET  http://localhost:8002/
  • GET  http://localhost:8002/health
  • GET  http://localhost:8002/metrics
  • GET  http://localhost:8002/products/
  • POST http://localhost:8002/products/
  • GET  http://localhost:8002/inventory/

Order Service Direct Access:
  • GET  http://localhost:8003/
  • GET  http://localhost:8003/health
  • GET  http://localhost:8003/metrics
  • GET  http://localhost:8003/orders/
  • POST http://localhost:8003/orders/
  • GET  http://localhost:8003/carts/

🌐 Infrastructure Services
-------------------------
Database (PostgreSQL):
  • URL: http://localhost:8080 (Adminer - DB Admin Tool)
  • Host: postgres, Port: 5432
  • Databases: ecommerce_user, ecommerce_product, ecommerce_order

Message Queue (RabbitMQ):
  • Management UI: http://localhost:15672
  • Username: guest, Password: guest

Cache (Redis):
  • Port: 6379
  • Connection: redis://localhost:6379

Monitoring (Prometheus):
  • URL: http://localhost:9090

Dashboards (Grafana):
  • URL: http://localhost:3000
  • Username: admin, Password: admin

🧪 Sample API Tests
-------------------
Testing API Gateway routing:
curl -X GET http://localhost:8000/api/v1/auth/health || echo 'Note: Auth endpoints may require proper routing setup'

Testing Direct Service Access:
curl -X GET http://localhost:8001/auth/health || echo 'Note: Some endpoints may require implementation'

✅ All services are running and accessible!



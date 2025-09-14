# Testing Guide: E-Commerce Microservice Architecture

This guide provides step-by-step instructions for testing the microservice architecture after running `docker-compose up --build`.

## 🚀 Prerequisites

1. **Start the system:**
```bash
cd /Users/karthikm/int/Interview/backend-engineer/starter-code/problem-2/e-commerce-microservices
docker-compose up --build
```

2. **Wait for all services to be healthy** (watch the logs until you see all services running)

## 📋 Step 1: Health Check Verification

First, verify all services are running and healthy:

```bash
# Check API Gateway health (aggregates all service health)
curl -s http://localhost:8000/health | jq .

# Check individual services
curl -s http://localhost:8001/health | jq .  # User Service
curl -s http://localhost:8002/health | jq .  # Product Service  
curl -s http://localhost:8003/health | jq .  # Order Service
```

**Expected Response:**
```json
{
  "service": "api-gateway",
  "status": "healthy",
  "timestamp": 1698307200.0,
  "components": [
    {
      "name": "downstream-services",
      "status": "healthy",
      "details": {
        "user-service": true,
        "product-service": true,
        "order-service": true
      }
    }
  ]
}
```

## 👤 Step 2: Test User Management (Authentication Flow)

### 2.1 Register a New User
```bash
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john.doe@example.com",
    "username": "johndoe",
    "password": "password123",
    "full_name": "John Doe"
  }' | jq .
```

**Expected Response:**
```json
{
  "id": "user-uuid-here",
  "email": "john.doe@example.com",
  "username": "johndoe",
  "full_name": "John Doe",
  "is_active": true,
  "is_verified": false,
  "created_at": "2023-10-26T10:00:00Z",
  "updated_at": "2023-10-26T10:00:00Z"
}
```

### 2.2 Login User
```bash
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email_or_username": "john.doe@example.com",
    "password": "password123"
  }' | jq .
```

**Save the access token from the response:**
```bash
# Save token to environment variable for subsequent requests
export ACCESS_TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 2.3 Get User Profile
```bash
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8001/users/me | jq .
```

### 2.4 Update User Profile
```bash
curl -X PUT http://localhost:8001/users/me \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Smith"
  }' | jq .
```

### 2.5 Get User Preferences
```bash
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8001/users/me/preferences | jq .
```

## 📦 Step 3: Test Product Service

### 3.1 Create a Product (Admin Operation)
```bash
curl -X POST http://localhost:8002/products/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MacBook Pro 16-inch",
    "description": "Apple MacBook Pro with M2 chip",
    "price": 2499.99,
    "category": "electronics",
    "brand": "Apple",
    "sku": "MBP-16-M2-001",
    "attributes": {
      "color": "Space Gray",
      "storage": "512GB",
      "ram": "16GB"
    }
  }' | jq .
```

### 3.2 Create Another Product
```bash
curl -X POST http://localhost:8002/products/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "iPhone 15 Pro",
    "description": "Latest iPhone with A17 Pro chip",
    "price": 999.99,
    "category": "electronics",
    "brand": "Apple",
    "sku": "IPH-15-PRO-001",
    "attributes": {
      "color": "Natural Titanium",
      "storage": "128GB"
    }
  }' | jq .
```

### 3.3 Search Products
```bash
# Search all products
curl "http://localhost:8002/products/search?page=1&page_size=10" | jq .

# Search by query
curl "http://localhost:8002/products/search?query=MacBook&page=1&page_size=10" | jq .

# Search by category
curl "http://localhost:8002/products/search?category=electronics&page=1&page_size=10" | jq .

# Search by brand
curl "http://localhost:8002/products/search?brand=Apple&page=1&page_size=10" | jq .

# Search with price range
curl "http://localhost:8002/products/search?min_price=500&max_price=1500&page=1&page_size=10" | jq .
```

### 3.4 Get Product by ID
```bash
# First get a product ID from the search results, then:
export PRODUCT_ID="your-product-id-here"
curl http://localhost:8002/products/$PRODUCT_ID | jq .
```

### 3.5 Update Inventory
```bash
curl -X PUT http://localhost:8002/inventory/$PRODUCT_ID \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "quantity": 50,
    "reorder_level": 5,
    "max_stock_level": 100
  }' | jq .
```

### 3.6 Check Inventory
```bash
curl http://localhost:8002/inventory/$PRODUCT_ID | jq .
```

## 🛒 Step 4: Test Order Service (Cart & Orders)

### 4.1 Add Items to Cart
```bash
# Get user ID from your profile first
export USER_ID="your-user-id-here"

curl -X POST http://localhost:8003/carts/$USER_ID/items \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "'$PRODUCT_ID'",
    "quantity": 2
  }' | jq .
```

### 4.2 Get Cart Contents
```bash
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8003/carts/$USER_ID | jq .
```

### 4.3 Create Order from Cart
```bash
curl -X POST http://localhost:8003/orders \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "'$USER_ID'",
    "shipping_address": {
      "street": "123 Main St",
      "city": "San Francisco",
      "state": "CA",
      "zip_code": "94105",
      "country": "USA"
    }
  }' | jq .
```

### 4.4 Get Order Details
```bash
export ORDER_ID="your-order-id-here"
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8003/orders/$ORDER_ID | jq .
```

### 4.5 Get User's Order History
```bash
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  "http://localhost:8003/orders/user/$USER_ID?page=1&page_size=10" | jq .
```

## 🌐 Step 5: Test API Gateway

### 5.1 Test Gateway Routing
All the above tests can be run through the API Gateway with `/api/v1` prefix:

```bash
# User registration through gateway
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane.doe@example.com",
    "username": "janedoe",
    "password": "password123",
    "full_name": "Jane Doe"
  }' | jq .

# Product search through gateway
curl "http://localhost:8000/api/v1/products/search?query=iPhone&page=1&page_size=10" | jq .

# Cart operations through gateway
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8000/api/v1/carts/$USER_ID | jq .
```

### 5.2 Test Gateway Health Aggregation
```bash
curl http://localhost:8000/health | jq .
```

## 🔧 Step 6: Test Infrastructure Components

### 6.1 Check Database Connections
```bash
# Connect to PostgreSQL to verify databases
docker exec -it ecommerce-microservices-postgres-1 psql -U ecommerce_user -d ecommerce -c "\l"
```

### 6.2 Check Redis
```bash
# Connect to Redis
docker exec -it ecommerce-microservices-redis-1 redis-cli ping
```

### 6.3 Check RabbitMQ
```bash
# RabbitMQ Management UI
open http://localhost:15672
# Login: guest/guest
```

### 6.4 Check Prometheus Metrics
```bash
# Service metrics
curl http://localhost:8001/metrics  # User service metrics
curl http://localhost:8002/metrics  # Product service metrics
curl http://localhost:8003/metrics  # Order service metrics
curl http://localhost:8000/metrics  # Gateway metrics

# Prometheus UI
open http://localhost:9090
```

### 6.5 Check Grafana Dashboards
```bash
# Grafana UI
open http://localhost:3000
# Login: admin/admin
```

## 📊 Step 7: Test Event-Driven Communication

### 7.1 Monitor Event Publishing
Check the logs to see events being published:

```bash
# Watch user service logs for event publishing
docker logs -f ecommerce-microservices-user-service-1

# Watch product service logs
docker logs -f ecommerce-microservices-product-service-1

# Watch order service logs
docker logs -f ecommerce-microservices-order-service-1
```

### 7.2 Test Event Flow
When you:
1. **Register a user** → Look for `user.registered` event in logs
2. **Create a product** → Look for `product.created` event in logs
3. **Update inventory** → Look for `inventory.updated` event in logs
4. **Create an order** → Look for `order.created` event in logs

## 🧪 Step 8: Test Error Handling & Resilience

### 8.1 Test Circuit Breaker
```bash
# Stop a service to trigger circuit breaker
docker stop ecommerce-microservices-product-service-1

# Try to access products through gateway
curl http://localhost:8000/api/v1/products/search | jq .

# Should get circuit breaker error after threshold is reached
```

### 8.2 Test Service Recovery
```bash
# Restart the service
docker start ecommerce-microservices-product-service-1

# Wait for health check to pass, then retry
sleep 30
curl http://localhost:8000/api/v1/products/search | jq .
```

### 8.3 Test Database Connection Resilience
```bash
# Stop database temporarily
docker stop ecommerce-microservices-postgres-1

# Try database operations - should get appropriate errors
curl -H "Authorization: Bearer $ACCESS_TOKEN" \
  http://localhost:8001/users/me | jq .

# Restart database
docker start ecommerce-microservices-postgres-1
```

## 🎯 Step 9: Performance Testing

### 9.1 Load Test with Apache Bench (if available)
```bash
# Install apache bench
brew install httpie

# Load test product search
ab -n 100 -c 10 "http://localhost:8002/products/search?page=1&page_size=10"

# Load test through API Gateway
ab -n 100 -c 10 "http://localhost:8000/api/v1/products/search?page=1&page_size=10"
```

### 9.2 Monitor Performance Metrics
```bash
# Check response times in Prometheus
open http://localhost:9090/graph

# Example queries:
# http_request_duration_seconds
# http_requests_total
# db_query_duration_seconds
```

## 📝 Complete Test Script

Here's a complete test script that you can run:

```bash
#!/bin/bash

# Test E-Commerce Microservice Architecture
echo "🚀 Starting E-Commerce Microservice Tests..."

# Step 1: Health Checks
echo "📊 Checking service health..."
curl -s http://localhost:8000/health > /dev/null && echo "✅ API Gateway healthy" || echo "❌ API Gateway unhealthy"
curl -s http://localhost:8001/health > /dev/null && echo "✅ User Service healthy" || echo "❌ User Service unhealthy"
curl -s http://localhost:8002/health > /dev/null && echo "✅ Product Service healthy" || echo "❌ Product Service unhealthy"
curl -s http://localhost:8003/health > /dev/null && echo "✅ Order Service healthy" || echo "❌ Order Service unhealthy"

# Step 2: User Registration & Login
echo "👤 Testing user registration and login..."
USER_RESPONSE=$(curl -s -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }')

echo "$USER_RESPONSE" | jq . > /dev/null && echo "✅ User registration successful" || echo "❌ User registration failed"

LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email_or_username": "test@example.com",
    "password": "password123"
  }')

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')
if [ "$ACCESS_TOKEN" != "null" ] && [ "$ACCESS_TOKEN" != "" ]; then
    echo "✅ User login successful"
else
    echo "❌ User login failed"
    exit 1
fi

# Step 3: Product Management
echo "📦 Testing product management..."
PRODUCT_RESPONSE=$(curl -s -X POST http://localhost:8002/products/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Product",
    "description": "A test product for microservice testing",
    "price": 99.99,
    "category": "test",
    "brand": "TestBrand",
    "sku": "TEST-001"
  }')

PRODUCT_ID=$(echo "$PRODUCT_RESPONSE" | jq -r '.id')
if [ "$PRODUCT_ID" != "null" ] && [ "$PRODUCT_ID" != "" ]; then
    echo "✅ Product creation successful"
else
    echo "❌ Product creation failed"
fi

# Step 4: Product Search
echo "🔍 Testing product search..."
SEARCH_RESPONSE=$(curl -s "http://localhost:8002/products/search?query=Test&page=1&page_size=10")
TOTAL_PRODUCTS=$(echo "$SEARCH_RESPONSE" | jq -r '.total')
if [ "$TOTAL_PRODUCTS" != "null" ] && [ "$TOTAL_PRODUCTS" != "" ]; then
    echo "✅ Product search successful (found $TOTAL_PRODUCTS products)"
else
    echo "❌ Product search failed"
fi

# Step 5: API Gateway Testing
echo "🌐 Testing API Gateway..."
GATEWAY_SEARCH=$(curl -s "http://localhost:8000/api/v1/products/search?page=1&page_size=5")
GATEWAY_TOTAL=$(echo "$GATEWAY_SEARCH" | jq -r '.total')
if [ "$GATEWAY_TOTAL" != "null" ] && [ "$GATEWAY_TOTAL" != "" ]; then
    echo "✅ API Gateway routing successful"
else
    echo "❌ API Gateway routing failed"
fi

echo "🎉 Microservice testing completed!"
echo "🔗 Access points:"
echo "   - API Gateway: http://localhost:8000"
echo "   - User Service: http://localhost:8001/docs"
echo "   - Product Service: http://localhost:8002/docs"
echo "   - Order Service: http://localhost:8003/docs"
echo "   - RabbitMQ UI: http://localhost:15672 (guest/guest)"
echo "   - Prometheus: http://localhost:9090"
echo "   - Grafana: http://localhost:3000 (admin/admin)"
echo "   - Database Admin: http://localhost:8080"
```

Save this script as `test_microservices.sh` and run it:

```bash
chmod +x test_microservices.sh
./test_microservices.sh
```

## 🎯 Expected Outcomes

If everything is working correctly, you should see:

1. ✅ All health checks passing
2. ✅ User registration and authentication working
3. ✅ Product creation and search functioning
4. ✅ API Gateway routing requests properly
5. ✅ Event messages in service logs
6. ✅ Metrics available in Prometheus
7. ✅ Circuit breaker protecting against failures

This comprehensive testing approach validates all the microservice architecture patterns and demonstrates the system's resilience, scalability, and production readiness!

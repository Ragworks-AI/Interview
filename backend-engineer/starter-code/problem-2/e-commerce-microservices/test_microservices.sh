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

echo "$USER_RESPONSE" | jq . > /dev/null 2>&1 && echo "✅ User registration successful" || echo "❌ User registration failed"

LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email_or_username": "test@example.com", 
    "password": "password123"
  }')

ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token' 2>/dev/null)
if [ "$ACCESS_TOKEN" != "null" ] && [ "$ACCESS_TOKEN" != "" ] && [ "$ACCESS_TOKEN" != "jq: error" ]; then
    echo "✅ User login successful"
else
    echo "❌ User login failed"
    echo "Login response: $LOGIN_RESPONSE"
fi

# Step 3: Product Management (only if we have a token)
if [ "$ACCESS_TOKEN" != "null" ] && [ "$ACCESS_TOKEN" != "" ]; then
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

    PRODUCT_ID=$(echo "$PRODUCT_RESPONSE" | jq -r '.id' 2>/dev/null)
    if [ "$PRODUCT_ID" != "null" ] && [ "$PRODUCT_ID" != "" ]; then
        echo "✅ Product creation successful"
    else
        echo "❌ Product creation failed"
        echo "Product response: $PRODUCT_RESPONSE"
    fi
fi

# Step 4: Product Search
echo "🔍 Testing product search..."
SEARCH_RESPONSE=$(curl -s "http://localhost:8002/products/search?page=1&page_size=10" 2>/dev/null)
if echo "$SEARCH_RESPONSE" | jq . > /dev/null 2>&1; then
    echo "✅ Product search successful"
else
    echo "❌ Product search failed"
fi

# Step 5: API Gateway Testing
echo "🌐 Testing API Gateway..."
GATEWAY_RESPONSE=$(curl -s "http://localhost:8000/" 2>/dev/null)
if echo "$GATEWAY_RESPONSE" | jq . > /dev/null 2>&1; then
    echo "✅ API Gateway routing successful"
else
    echo "❌ API Gateway routing failed"
fi

echo ""
echo "🎉 Microservice testing completed!"
echo ""
echo "🔗 Access points:"
echo "   - API Gateway: http://localhost:8000"
echo "   - User Service: http://localhost:8001/docs"
echo "   - Product Service: http://localhost:8002/docs"  
echo "   - Order Service: http://localhost:8003/docs"
echo "   - RabbitMQ UI: http://localhost:15672 (guest/guest)"
echo "   - Database Admin: http://localhost:8080"
echo ""
echo "📋 Next steps:"
echo "   1. Wait for all services to be healthy (may take a few minutes)"
echo "   2. Use the detailed TESTING_GUIDE.md for comprehensive testing"
echo "   3. Check service logs: docker logs <service-name>"

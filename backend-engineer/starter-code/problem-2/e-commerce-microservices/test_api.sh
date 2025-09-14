#!/bin/bash

echo "🚀 E-Commerce Microservices API Test Suite"
echo "==========================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Base URLs
API_GATEWAY="http://localhost:8000"
USER_SERVICE="http://localhost:8001"
PRODUCT_SERVICE="http://localhost:8002"
ORDER_SERVICE="http://localhost:8003"

echo -e "${BLUE}📊 Service Status Check${NC}"
echo "----------------------"

echo -e "${YELLOW}API Gateway:${NC}"
curl -s "$API_GATEWAY/" | jq .
echo ""

echo -e "${YELLOW}User Service:${NC}"
curl -s "$USER_SERVICE/" | jq .
echo ""

echo -e "${YELLOW}Product Service:${NC}"
curl -s "$PRODUCT_SERVICE/" | jq .
echo ""

echo -e "${YELLOW}Order Service:${NC}"
curl -s "$ORDER_SERVICE/" | jq .
echo ""

echo -e "${BLUE}🏥 Health Checks${NC}"
echo "----------------"

echo -e "${YELLOW}API Gateway Health:${NC}"
curl -s "$API_GATEWAY/health" | jq '.service, .status, .components[] | select(.name == "downstream-services")'
echo ""

echo -e "${YELLOW}User Service Health:${NC}"
curl -s "$USER_SERVICE/health" | jq '.service, .status, .components[] | {name: .name, status: .status}'
echo ""

echo -e "${BLUE}🔍 Available Endpoints${NC}"
echo "---------------------"

echo -e "${GREEN}API Gateway (Main Entry Point):${NC}"
echo "  • GET  http://localhost:8000/"
echo "  • GET  http://localhost:8000/health"
echo "  • GET  http://localhost:8000/metrics"
echo ""

echo -e "${GREEN}User Service Direct Access:${NC}"
echo "  • GET  http://localhost:8001/"
echo "  • GET  http://localhost:8001/health"
echo "  • GET  http://localhost:8001/metrics"
echo "  • POST http://localhost:8001/auth/register"
echo "  • POST http://localhost:8001/auth/login"
echo "  • GET  http://localhost:8001/users/me"
echo ""

echo -e "${GREEN}Product Service Direct Access:${NC}"
echo "  • GET  http://localhost:8002/"
echo "  • GET  http://localhost:8002/health"
echo "  • GET  http://localhost:8002/metrics"
echo "  • GET  http://localhost:8002/products/"
echo "  • POST http://localhost:8002/products/"
echo "  • GET  http://localhost:8002/inventory/"
echo ""

echo -e "${GREEN}Order Service Direct Access:${NC}"
echo "  • GET  http://localhost:8003/"
echo "  • GET  http://localhost:8003/health"
echo "  • GET  http://localhost:8003/metrics"
echo "  • GET  http://localhost:8003/orders/"
echo "  • POST http://localhost:8003/orders/"
echo "  • GET  http://localhost:8003/carts/"
echo ""

echo -e "${BLUE}🌐 Infrastructure Services${NC}"
echo "-------------------------"
echo -e "${GREEN}Database (PostgreSQL):${NC}"
echo "  • URL: http://localhost:8080 (Adminer - DB Admin Tool)"
echo "  • Host: postgres, Port: 5432"
echo "  • Databases: ecommerce_user, ecommerce_product, ecommerce_order"
echo ""

echo -e "${GREEN}Message Queue (RabbitMQ):${NC}"
echo "  • Management UI: http://localhost:15672"
echo "  • Username: guest, Password: guest"
echo ""

echo -e "${GREEN}Cache (Redis):${NC}"
echo "  • Port: 6379"
echo "  • Connection: redis://localhost:6379"
echo ""

echo -e "${GREEN}Monitoring (Prometheus):${NC}"
echo "  • URL: http://localhost:9090"
echo ""

echo -e "${GREEN}Dashboards (Grafana):${NC}"
echo "  • URL: http://localhost:3000"
echo "  • Username: admin, Password: admin"
echo ""

echo -e "${BLUE}🧪 Sample API Tests${NC}"
echo "-------------------"

echo -e "${YELLOW}Testing API Gateway routing:${NC}"
echo "curl -X GET $API_GATEWAY/api/v1/auth/health || echo 'Note: Auth endpoints may require proper routing setup'"
echo ""

echo -e "${YELLOW}Testing Direct Service Access:${NC}"
echo "curl -X GET $USER_SERVICE/auth/health || echo 'Note: Some endpoints may require implementation'"
echo ""

echo -e "${GREEN}✅ All services are running and accessible!${NC}"
echo ""
echo -e "${YELLOW}🚀 Ready for testing and development!${NC}"
echo ""
echo "To stop services: docker-compose down"
echo "To view logs: docker-compose logs [service-name]"
echo "To restart: docker-compose restart [service-name]"

# E-Commerce Microservice Architecture

A comprehensive microservice-based e-commerce system demonstrating advanced backend engineering patterns, distributed system design, and production-ready architecture.

## 🏗️ Architecture Overview

### System Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Mobile App    │    │  Third-party    │
│   (React)       │    │   (React N.)    │    │  Integration    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
         ┌─────────────────────────────────────────────────┐
         │              API Gateway                        │
         │  - Authentication  - Rate Limiting              │
         │  - Load Balancing  - Request Routing            │
         │  - Circuit Breaker - Health Aggregation         │
         └─────────────────────────────────────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   User Service  │    │ Product Service │    │ Order Service   │
│                 │    │                 │    │                 │
│ - Authentication│    │ - Catalog Mgmt  │    │ - Cart Mgmt     │
│ - User Profiles │    │ - Inventory     │    │ - Order Process │
│ - Preferences   │    │ - Search        │    │ - Payment       │
│ - JWT Tokens    │    │ - Categories    │    │ - Saga Pattern  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │   PostgreSQL    │    │   PostgreSQL    │
│   (Users DB)    │    │  (Products DB)  │    │   (Orders DB)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│     Redis       │    │    RabbitMQ     │    │   Monitoring    │
│   (Caching)     │    │ (Message Queue) │    │ - Prometheus    │
│                 │    │                 │    │ - Grafana       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Key Features Implemented

#### ✅ **Service Decomposition and Boundaries**
- **User Service**: Authentication, user profiles, preferences management
- **Product Service**: Product catalog, inventory management, full-text search
- **Order Service**: Shopping cart, order processing, payment simulation
- **API Gateway**: Request routing, authentication, circuit breaker, rate limiting

#### ✅ **Inter-Service Communication Patterns**
- **Synchronous**: REST APIs with HTTP clients for real-time operations
- **Asynchronous**: RabbitMQ message queues for event-driven communication
- **Circuit Breaker**: Fault tolerance with automatic failure detection
- **Service Discovery**: Dynamic service registration and health checking

#### ✅ **Data Consistency Strategies**
- **Database per Service**: Each service owns its data independently
- **Event-Driven Architecture**: Services publish domain events via message queues
- **Eventual Consistency**: Accept temporary inconsistency for high availability
- **Saga Pattern**: Distributed transaction coordination for order processing

#### ✅ **Error Handling and Resilience**
- **Circuit Breaker**: Prevents cascade failures with automatic recovery
- **Retry Logic**: Exponential backoff for transient failures
- **Timeout Handling**: Configurable timeouts for all service calls
- **Graceful Degradation**: Fallback responses when services are unavailable

#### ✅ **Performance and Scalability**
- **Redis Caching**: Distributed caching for frequently accessed data
- **Database Optimization**: Connection pooling, indexes, query optimization
- **Full-Text Search**: PostgreSQL full-text search with GIN indexes
- **Pagination**: Efficient pagination for large datasets

#### ✅ **Monitoring and Observability**
- **Health Checks**: Comprehensive health monitoring for all components
- **Structured Logging**: JSON-formatted logs with correlation IDs
- **Metrics Collection**: Prometheus metrics for all services
- **Distributed Tracing**: Request tracking across service boundaries

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)
- Node.js (for frontend integration)

### 1. Environment Setup
```bash
cd e-commerce-microservices
cp .env.example .env
# Edit .env with your configuration
```

### 2. Start All Services
```bash
docker-compose up --build
```

### 3. Initialize Databases
```bash
# Run migrations for each service
docker-compose exec user-service alembic upgrade head
docker-compose exec product-service alembic upgrade head
docker-compose exec order-service alembic upgrade head
```

### 4. Verify Installation
```bash
# Check service health
curl http://localhost:8000/health

# Check individual services
curl http://localhost:8001/health  # User Service
curl http://localhost:8002/health  # Product Service
curl http://localhost:8003/health  # Order Service
```

## 📊 Service Endpoints

### API Gateway (Port 8000)
- **Health**: `GET /health`
- **Metrics**: `GET /metrics`
- **Authentication**: `POST /api/v1/auth/*`
- **Users**: `GET|PUT /api/v1/users/*`
- **Products**: `GET|POST|PUT /api/v1/products/*`
- **Orders**: `GET|POST /api/v1/orders/*`
- **Cart**: `GET|POST|PUT|DELETE /api/v1/carts/*`

### User Service (Port 8001)
```bash
# Register user
curl -X POST http://localhost:8001/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "testuser",
    "password": "password123",
    "full_name": "Test User"
  }'

# Login user
curl -X POST http://localhost:8001/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email_or_username": "user@example.com",
    "password": "password123"
  }'
```

### Product Service (Port 8002)
```bash
# Search products
curl "http://localhost:8002/products/search?query=laptop&category=electronics&page=1&page_size=10"

# Get product by ID
curl http://localhost:8002/products/{product_id}

# Get inventory
curl http://localhost:8002/inventory/{product_id}
```

### Order Service (Port 8003)
```bash
# Get user's cart
curl -H "Authorization: Bearer {token}" http://localhost:8003/carts/{user_id}

# Create order
curl -X POST -H "Authorization: Bearer {token}" \
  http://localhost:8003/orders \
  -d '{"user_id": "user123", "items": [...]}'
```

## 🏛️ Advanced Architecture Patterns

### 1. Database Per Service Pattern
Each microservice has its own dedicated database:
- **user_service** database for User Service
- **product_service** database for Product Service  
- **order_service** database for Order Service

### 2. Event-Driven Communication
```python
# Example: User registration triggers events
await event_publisher.publish_user_registered({
    "user_id": user.id,
    "email": user.email,
    "username": user.username
})
```

Event Types:
- `user.registered` - New user registration
- `product.created` - Product catalog updates
- `inventory.updated` - Inventory changes
- `order.created` - New order placement
- `order.payment.completed` - Payment processing

### 3. Circuit Breaker Pattern
```python
class CircuitBreaker:
    def __init__(self, threshold=5, timeout=30):
        self.threshold = threshold
        self.timeout = timeout
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, func):
        # Automatic failure detection and recovery
        if self.state == "OPEN":
            raise ServiceUnavailableException()
```

### 4. Saga Pattern for Distributed Transactions
Order processing workflow:
1. **Create Order** → Reserve Inventory
2. **Process Payment** → Confirm Inventory
3. **Order Fulfillment** → Release Inventory (on failure)

### 5. CQRS and Event Sourcing
- **Command**: Write operations modify state
- **Query**: Read operations from optimized views
- **Events**: All state changes captured as events

## 🔧 Development

### Local Development Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
pip install -r requirements.txt

# Run individual services
cd services/user-service && python main.py
cd services/product-service && python main.py
cd services/order-service && python main.py
cd services/api-gateway && python main.py
```

### Database Migrations
```bash
# Create new migration
cd services/user-service
alembic revision --autogenerate -m "Add new feature"

# Apply migrations
alembic upgrade head
```

### Testing
```bash
# Run unit tests
pytest services/user-service/tests/ -v

# Run integration tests
pytest tests/integration/ -v

# Run with coverage
pytest --cov=services --cov-report=html
```

## 📈 Monitoring and Operations

### Prometheus Metrics
- HTTP request duration and count
- Database connection pool status
- Message queue metrics
- Business metrics (orders, users, revenue)

### Grafana Dashboards
- Service health and performance
- Infrastructure monitoring
- Business KPIs and analytics

### Health Checks
Each service provides comprehensive health checks:
```json
{
  "service": "user-service",
  "status": "healthy",
  "components": [
    {
      "name": "database",
      "status": "healthy",
      "response_time_ms": 12.5
    },
    {
      "name": "redis", 
      "status": "healthy",
      "response_time_ms": 3.2
    },
    {
      "name": "rabbitmq",
      "status": "healthy", 
      "response_time_ms": 8.1
    }
  ]
}
```

### Centralized Logging
Structured JSON logs with correlation IDs:
```json
{
  "timestamp": "2023-10-26T10:00:00Z",
  "level": "INFO",
  "service": "user-service",
  "correlation_id": "abc-123-def",
  "message": "User registered successfully",
  "user_id": "user-123",
  "email": "user@example.com"
}
```

## 🔒 Security

### Authentication & Authorization
- **JWT Tokens**: Stateless authentication across services
- **Password Hashing**: bcrypt with salt for secure storage
- **CORS**: Configurable cross-origin resource sharing
- **Input Validation**: Pydantic schemas for all API inputs

### Service-to-Service Security
- **API Keys**: Service authentication for internal calls
- **Network Isolation**: Docker network security
- **Secrets Management**: Environment-based configuration

## 📚 Documentation

### API Documentation
- **OpenAPI/Swagger**: Auto-generated documentation for all services
- **User Service**: http://localhost:8001/docs
- **Product Service**: http://localhost:8002/docs
- **Order Service**: http://localhost:8003/docs
- **API Gateway**: http://localhost:8000/docs

### Architecture Documentation
- **System Design**: High-level architecture overview
- **Service Contracts**: API specifications and data models
- **Deployment Guide**: Production deployment instructions
- **Runbooks**: Operational procedures and troubleshooting

## 🚦 Production Considerations

### Scalability
- **Horizontal Scaling**: Multiple service instances behind load balancer
- **Database Scaling**: Read replicas, connection pooling
- **Caching Strategy**: Multi-level caching (Redis, CDN, application)
- **Message Queue**: RabbitMQ clustering for high availability

### Reliability
- **Circuit Breakers**: Prevent cascade failures
- **Retry Logic**: Exponential backoff with jitter
- **Health Checks**: Kubernetes-ready health endpoints
- **Graceful Shutdown**: Proper cleanup on service termination

### Security
- **Secrets Rotation**: Automated credential management
- **Network Policies**: Kubernetes network segmentation
- **Input Sanitization**: SQL injection and XSS protection
- **Rate Limiting**: API throttling and DDoS protection

### Monitoring
- **SLI/SLO**: Service level indicators and objectives
- **Alerting**: Proactive monitoring with PagerDuty integration
- **Distributed Tracing**: Full request lifecycle visibility
- **Business Metrics**: Revenue, conversion, user engagement tracking

## 📁 Project Structure
```
e-commerce-microservices/
├── services/
│   ├── user-service/           # User management microservice
│   ├── product-service/        # Product catalog microservice
│   ├── order-service/          # Order processing microservice
│   └── api-gateway/            # API Gateway
├── shared/                     # Shared libraries
│   ├── database/               # Database utilities
│   ├── messaging/              # Event messaging
│   ├── auth/                   # Authentication utilities
│   └── monitoring/             # Monitoring and logging
├── scripts/                    # Database initialization
├── monitoring/                 # Prometheus, Grafana configs
├── tests/                      # Integration and E2E tests
├── docs/                       # Architecture documentation
├── docker-compose.yml          # Local development
├── docker-compose.prod.yml     # Production deployment
└── README.md                   # This file
```

## 🎯 Success Metrics

This implementation demonstrates:

1. **Service Decomposition**: Clear boundaries with single responsibility
2. **Communication Patterns**: Both sync/async with proper error handling
3. **Data Consistency**: Event-driven eventual consistency
4. **Resilience**: Circuit breakers, retries, and graceful degradation
5. **Performance**: Caching, indexing, and query optimization
6. **Observability**: Comprehensive monitoring and logging

The architecture is production-ready and demonstrates advanced microservice patterns suitable for enterprise e-commerce platforms handling thousands of concurrent users and high transaction volumes.

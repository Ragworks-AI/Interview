import os
import sys
import httpx
from contextlib import asynccontextmanager
from typing import Optional

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from fastapi import FastAPI, HTTPException, Depends, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from dotenv import load_dotenv

from shared.auth import get_current_user, UserClaims
from shared.monitoring import setup_logging, setup_metrics, get_metrics_response, HealthChecker
from shared.monitoring.metrics import MetricsMiddleware
from shared.monitoring.logging import RequestLoggingMiddleware

load_dotenv()

# Service configuration
SERVICE_NAME = "api-gateway"
PORT = int(os.getenv("API_GATEWAY_PORT", "8000"))

# Service URLs
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://localhost:8002")
ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://localhost:8003")

# Circuit breaker configuration
CIRCUIT_BREAKER_THRESHOLD = 5
CIRCUIT_BREAKER_TIMEOUT = 30

security = HTTPBearer(auto_error=False)


class CircuitBreaker:
    """Simple circuit breaker implementation."""
    
    def __init__(self, threshold: int = 5, timeout: int = 30):
        self.threshold = threshold
        self.timeout = timeout
        self.failure_count = 0
        self.last_failure_time = 0
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, func, *args, **kwargs):
        """Execute function with circuit breaker protection."""
        import time
        
        if self.state == "OPEN":
            if time.time() - self.last_failure_time > self.timeout:
                self.state = "HALF_OPEN"
            else:
                raise HTTPException(status_code=503, detail="Service unavailable - Circuit breaker open")
        
        try:
            result = await func(*args, **kwargs)
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            return result
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = time.time()
            
            if self.failure_count >= self.threshold:
                self.state = "OPEN"
            
            raise e


# Circuit breakers for each service
user_service_cb = CircuitBreaker(CIRCUIT_BREAKER_THRESHOLD, CIRCUIT_BREAKER_TIMEOUT)
product_service_cb = CircuitBreaker(CIRCUIT_BREAKER_THRESHOLD, CIRCUIT_BREAKER_TIMEOUT)
order_service_cb = CircuitBreaker(CIRCUIT_BREAKER_THRESHOLD, CIRCUIT_BREAKER_TIMEOUT)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Initialize components
    setup_logging(SERVICE_NAME)
    # setup_metrics(SERVICE_NAME)  # Temporarily disabled
    
    # Create health checker
    app.state.health_checker = HealthChecker(SERVICE_NAME)
    
    # HTTP client for service communication
    app.state.http_client = httpx.AsyncClient(timeout=30.0)
    
    yield
    
    # Cleanup
    await app.state.http_client.aclose()


# Create FastAPI application
app = FastAPI(
    title="E-Commerce API Gateway",
    description="API Gateway for E-Commerce Microservices",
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

# app.add_middleware(MetricsMiddleware, service_name=SERVICE_NAME)  # Temporarily disabled
app.add_middleware(RequestLoggingMiddleware, service_name=SERVICE_NAME)


async def forward_request(
    request: Request,
    service_url: str,
    path: str,
    circuit_breaker: CircuitBreaker,
    auth_required: bool = True
):
    """Forward request to downstream service with circuit breaker protection."""
    
    async def make_request():
        # Prepare headers
        headers = dict(request.headers)
        if "host" in headers:
            del headers["host"]
        
        # Get request body
        body = await request.body()
        
        # Prepare URL
        target_url = f"{service_url}{path}"
        if request.query_params:
            target_url += f"?{request.query_params}"
        
        # Make request
        response = await app.state.http_client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body
        )
        
        return response
    
    try:
        response = await circuit_breaker.call(make_request)
        
        # Return response
        return Response(
            content=response.content,
            status_code=response.status_code,
            headers=dict(response.headers),
            media_type=response.headers.get("content-type")
        )
        
    except httpx.TimeoutException:
        raise HTTPException(status_code=504, detail="Service timeout")
    except httpx.ConnectError:
        raise HTTPException(status_code=503, detail="Service unavailable")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Service error: {str(e)}")


# Health check endpoints
@app.get("/health")
async def health_check():
    """Gateway health check."""
    health = await app.state.health_checker.check_health()
    
    # Also check downstream services
    services_health = {}
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            # Check user service
            try:
                response = await client.get(f"{USER_SERVICE_URL}/health")
                services_health["user-service"] = response.status_code == 200
            except:
                services_health["user-service"] = False
            
            # Check product service
            try:
                response = await client.get(f"{PRODUCT_SERVICE_URL}/health")
                services_health["product-service"] = response.status_code == 200
            except:
                services_health["product-service"] = False
            
            # Check order service
            try:
                response = await client.get(f"{ORDER_SERVICE_URL}/health")
                services_health["order-service"] = response.status_code == 200
            except:
                services_health["order-service"] = False
    except:
        pass
    
    health.components.extend([
        {
            "name": "downstream-services",
            "status": "healthy" if all(services_health.values()) else "degraded",
            "details": services_health
        }
    ])
    
    return health


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    # Temporarily return empty metrics
    return {"metrics": "disabled temporarily"}


# User service routes
@app.api_route("/api/v1/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def user_auth_proxy(request: Request, path: str):
    """Proxy authentication requests to user service."""
    return await forward_request(
        request, USER_SERVICE_URL, f"/auth/{path}", user_service_cb, auth_required=False
    )


@app.api_route("/api/v1/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def user_proxy(request: Request, path: str, current_user: UserClaims = Depends(get_current_user)):
    """Proxy user requests to user service."""
    return await forward_request(
        request, USER_SERVICE_URL, f"/users/{path}", user_service_cb
    )


# Product service routes
@app.api_route("/api/v1/products/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def product_proxy(request: Request, path: str):
    """Proxy product requests to product service."""
    # Some endpoints might not require auth (e.g., product listing)
    auth_required = request.method in ["POST", "PUT", "DELETE"]
    return await forward_request(
        request, PRODUCT_SERVICE_URL, f"/products/{path}", product_service_cb, auth_required
    )


@app.api_route("/api/v1/inventory/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def inventory_proxy(request: Request, path: str, current_user: UserClaims = Depends(get_current_user)):
    """Proxy inventory requests to product service."""
    return await forward_request(
        request, PRODUCT_SERVICE_URL, f"/inventory/{path}", product_service_cb
    )


# Order service routes
@app.api_route("/api/v1/orders/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def order_proxy(request: Request, path: str, current_user: UserClaims = Depends(get_current_user)):
    """Proxy order requests to order service."""
    return await forward_request(
        request, ORDER_SERVICE_URL, f"/orders/{path}", order_service_cb
    )


@app.api_route("/api/v1/carts/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def cart_proxy(request: Request, path: str, current_user: UserClaims = Depends(get_current_user)):
    """Proxy cart requests to order service."""
    return await forward_request(
        request, ORDER_SERVICE_URL, f"/carts/{path}", order_service_cb
    )


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "E-Commerce API Gateway",
        "version": "1.0.0",
        "status": "running",
        "services": {
            "user-service": USER_SERVICE_URL,
            "product-service": PRODUCT_SERVICE_URL,
            "order-service": ORDER_SERVICE_URL
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True if os.getenv("ENVIRONMENT") == "development" else False
    )

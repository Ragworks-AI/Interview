import os
import sys
import asyncio
from contextlib import asynccontextmanager

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Import shared modules
from shared.database import initialize_database
from shared.messaging import initialize_rabbitmq
from shared.monitoring import setup_logging, setup_metrics, get_metrics_response, HealthChecker
from shared.monitoring.metrics import MetricsMiddleware
from shared.monitoring.logging import RequestLoggingMiddleware

# Import service modules
from models import User, UserPreferences
from schemas import (
    UserCreateRequest, UserResponse, UserUpdateRequest,
    LoginRequest, LoginResponse, PreferencesResponse, PreferencesUpdateRequest
)
from services import UserService, AuthService
from api import auth_router, users_router


load_dotenv()

# Service configuration
SERVICE_NAME = "user-service"
DATABASE_URL = os.getenv("USER_SERVICE_DATABASE_URL")
PORT = int(os.getenv("USER_SERVICE_PORT", "8001"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Initialize components
    setup_logging(SERVICE_NAME)
    # setup_metrics(SERVICE_NAME)  # Temporarily disabled
    
    # Initialize database (with retry)
    try:
        initialize_database(DATABASE_URL)
        print(f"✅ {SERVICE_NAME} database initialized")
    except Exception as e:
        print(f"Warning: Could not initialize database: {e}")
    
    try:
        initialize_rabbitmq()
        print(f"✅ {SERVICE_NAME} connected to RabbitMQ")
    except Exception as e:
        print(f"Warning: Could not connect to RabbitMQ: {e}")
    
    # Create health checker
    app.state.health_checker = HealthChecker(SERVICE_NAME)
    
    yield
    
    # Cleanup would go here
    pass


# Create FastAPI application
app = FastAPI(
    title="User Service",
    description="Microservice for user management, authentication, and preferences",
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

# Add custom middleware
# app.add_middleware(MetricsMiddleware, service_name=SERVICE_NAME)  # Temporarily disabled
app.add_middleware(RequestLoggingMiddleware, service_name=SERVICE_NAME)

# Include routers
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(users_router, prefix="/users", tags=["Users"])


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    health = await app.state.health_checker.check_health()
    return health


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    # Temporarily return empty metrics
    return {"metrics": "disabled temporarily"}


@app.get("/")
async def root():
    """Root endpoint."""
    return {"service": SERVICE_NAME, "status": "running", "version": "1.0.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=PORT,
        reload=True if os.getenv("ENVIRONMENT") == "development" else False
    )

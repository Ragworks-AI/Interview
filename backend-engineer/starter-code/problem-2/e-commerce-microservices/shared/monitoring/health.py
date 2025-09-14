import asyncio
import time
from typing import Dict, List, Callable, Any
from pydantic import BaseModel
from enum import Enum
from ..database.base import database_manager
import redis
import pika


class HealthStatus(str, Enum):
    """Health check status."""
    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"


class ComponentHealth(BaseModel):
    """Health status of a component."""
    name: str
    status: HealthStatus
    message: str = ""
    response_time_ms: float = 0
    details: Dict[str, Any] = {}


class ServiceHealth(BaseModel):
    """Overall service health."""
    service: str
    status: HealthStatus
    timestamp: float
    components: List[ComponentHealth]
    uptime_seconds: float


class HealthChecker:
    """Health check coordinator."""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.start_time = time.time()
        self.checks: Dict[str, Callable] = {}
        self._register_default_checks()
    
    def _register_default_checks(self):
        """Register default health checks."""
        self.checks["database"] = self._check_database
        self.checks["redis"] = self._check_redis
        self.checks["rabbitmq"] = self._check_rabbitmq
    
    def register_check(self, name: str, check_func: Callable):
        """Register a custom health check."""
        self.checks[name] = check_func
    
    async def _check_database(self) -> ComponentHealth:
        """Check database connectivity."""
        start_time = time.time()
        
        try:
            if database_manager is None:
                return ComponentHealth(
                    name="database",
                    status=HealthStatus.UNHEALTHY,
                    message="Database not initialized"
                )
            
            # Simple connectivity check
            async with database_manager.get_session() as session:
                await session.execute("SELECT 1")
            
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="database",
                status=HealthStatus.HEALTHY,
                message="Connected",
                response_time_ms=response_time
            )
        
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="database",
                status=HealthStatus.UNHEALTHY,
                message=f"Connection failed: {str(e)}",
                response_time_ms=response_time
            )
    
    async def _check_redis(self) -> ComponentHealth:
        """Check Redis connectivity."""
        start_time = time.time()
        
        try:
            import os
            redis_url = os.getenv("REDIS_DATABASE_URL", "redis://localhost:6379")
            
            # Create Redis connection
            r = redis.from_url(redis_url)
            
            # Simple ping
            await asyncio.get_event_loop().run_in_executor(None, r.ping)
            
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="redis",
                status=HealthStatus.HEALTHY,
                message="Connected",
                response_time_ms=response_time
            )
        
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="redis",
                status=HealthStatus.UNHEALTHY,
                message=f"Connection failed: {str(e)}",
                response_time_ms=response_time
            )
    
    async def _check_rabbitmq(self) -> ComponentHealth:
        """Check RabbitMQ connectivity."""
        start_time = time.time()
        
        try:
            import os
            rabbitmq_url = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")
            
            # Create connection
            def check_connection():
                parameters = pika.URLParameters(rabbitmq_url)
                connection = pika.BlockingConnection(parameters)
                channel = connection.channel()
                connection.close()
            
            await asyncio.get_event_loop().run_in_executor(None, check_connection)
            
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="rabbitmq",
                status=HealthStatus.HEALTHY,
                message="Connected",
                response_time_ms=response_time
            )
        
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            
            return ComponentHealth(
                name="rabbitmq",
                status=HealthStatus.UNHEALTHY,
                message=f"Connection failed: {str(e)}",
                response_time_ms=response_time
            )
    
    async def check_health(self) -> ServiceHealth:
        """Perform all health checks."""
        components = []
        
        # Run all health checks
        for name, check_func in self.checks.items():
            try:
                component_health = await check_func()
                components.append(component_health)
            except Exception as e:
                components.append(ComponentHealth(
                    name=name,
                    status=HealthStatus.UNHEALTHY,
                    message=f"Health check failed: {str(e)}"
                ))
        
        # Determine overall status
        unhealthy_count = sum(1 for c in components if c.status == HealthStatus.UNHEALTHY)
        degraded_count = sum(1 for c in components if c.status == HealthStatus.DEGRADED)
        
        if unhealthy_count > 0:
            overall_status = HealthStatus.UNHEALTHY
        elif degraded_count > 0:
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.HEALTHY
        
        return ServiceHealth(
            service=self.service_name,
            status=overall_status,
            timestamp=time.time(),
            components=components,
            uptime_seconds=time.time() - self.start_time
        )

from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST, CollectorRegistry, REGISTRY
from fastapi import Response
import time
from typing import Dict
import os


class MetricsCollector:
    """Prometheus metrics collector for microservices."""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        # Create a service-specific registry
        self.registry = CollectorRegistry()
        
        # HTTP metrics
        self.http_requests_total = Counter(
            f'{service_name}_http_requests_total',
            'Total HTTP requests',
            ['service', 'method', 'endpoint', 'status_code'],
            registry=self.registry
        )
        
        self.http_request_duration = Histogram(
            f'{service_name}_http_request_duration_seconds',
            'HTTP request duration',
            ['service', 'method', 'endpoint'],
            registry=self.registry
        )
        
        # Database metrics
        self.db_connections_active = Gauge(
            f'{service_name}_db_connections_active',
            'Active database connections',
            ['service', 'database'],
            registry=self.registry
        )
        
        self.db_query_duration = Histogram(
            f'{service_name}_db_query_duration_seconds',
            'Database query duration',
            ['service', 'query_type'],
            registry=self.registry
        )
        
        # Business metrics
        self.business_events_total = Counter(
            f'{service_name}_business_events_total',
            'Total business events',
            ['service', 'event_type'],
            registry=self.registry
        )
        
        # Cache metrics
        self.cache_hits_total = Counter(
            f'{service_name}_cache_hits_total',
            'Total cache hits',
            ['service', 'cache_type'],
            registry=self.registry
        )
        
        self.cache_misses_total = Counter(
            f'{service_name}_cache_misses_total',
            'Total cache misses',
            ['service', 'cache_type'],
            registry=self.registry
        )
        
        # Message queue metrics
        self.messages_published_total = Counter(
            f'{service_name}_messages_published_total',
            'Total messages published',
            ['service', 'event_type'],
            registry=self.registry
        )
        
        self.messages_consumed_total = Counter(
            f'{service_name}_messages_consumed_total',
            'Total messages consumed',
            ['service', 'event_type'],
            registry=self.registry
        )
    
    def record_http_request(self, method: str, endpoint: str, status_code: int, duration: float):
        """Record HTTP request metrics."""
        self.http_requests_total.labels(
            service=self.service_name,
            method=method,
            endpoint=endpoint,
            status_code=status_code
        ).inc()
        
        self.http_request_duration.labels(
            service=self.service_name,
            method=method,
            endpoint=endpoint
        ).observe(duration)
    
    def record_db_query(self, query_type: str, duration: float):
        """Record database query metrics."""
        self.db_query_duration.labels(
            service=self.service_name,
            query_type=query_type
        ).observe(duration)
    
    def record_business_event(self, event_type: str):
        """Record business event metrics."""
        self.business_events_total.labels(
            service=self.service_name,
            event_type=event_type
        ).inc()
    
    def record_cache_hit(self, cache_type: str = "redis"):
        """Record cache hit."""
        self.cache_hits_total.labels(
            service=self.service_name,
            cache_type=cache_type
        ).inc()
    
    def record_cache_miss(self, cache_type: str = "redis"):
        """Record cache miss."""
        self.cache_misses_total.labels(
            service=self.service_name,
            cache_type=cache_type
        ).inc()
    
    def record_message_published(self, event_type: str):
        """Record published message."""
        self.messages_published_total.labels(
            service=self.service_name,
            event_type=event_type
        ).inc()
    
    def record_message_consumed(self, event_type: str):
        """Record consumed message."""
        self.messages_consumed_total.labels(
            service=self.service_name,
            event_type=event_type
        ).inc()


# Global metrics collector
metrics_collector: MetricsCollector = None


def setup_metrics(service_name: str):
    """Initialize metrics collector."""
    global metrics_collector
    if metrics_collector is None:
        metrics_collector = MetricsCollector(service_name)
    return metrics_collector


def get_metrics_response():
    """Generate Prometheus metrics response."""
    if metrics_collector and metrics_collector.registry:
        return Response(
            generate_latest(metrics_collector.registry),
            media_type=CONTENT_TYPE_LATEST
        )
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )


class MetricsMiddleware:
    """Middleware for automatic HTTP metrics collection."""
    
    def __init__(self, app, service_name: str):
        self.app = app
        self.service_name = service_name
        if not metrics_collector:
            setup_metrics(service_name)
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            start_time = time.time()
            method = scope.get("method", "UNKNOWN")
            path = scope.get("path", "/")
            
            # Capture response info
            status_code = 200
            
            async def send_wrapper(message):
                nonlocal status_code
                if message["type"] == "http.response.start":
                    status_code = message.get("status", 200)
                await send(message)
            
            await self.app(scope, receive, send_wrapper)
            
            # Record metrics
            duration = time.time() - start_time
            if metrics_collector:
                metrics_collector.record_http_request(
                    method=method,
                    endpoint=path,
                    status_code=status_code,
                    duration=duration
                )
        else:
            await self.app(scope, receive, send)

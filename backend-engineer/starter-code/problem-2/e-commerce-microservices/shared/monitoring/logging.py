import logging
import structlog
import sys
import os
from typing import Dict, Any


def setup_logging(service_name: str, log_level: str = None):
    """Configure structured logging for the service."""
    
    log_level = log_level or os.getenv("LOG_LEVEL", "INFO")
    
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, log_level.upper())
    )
    
    # Get the root logger and add service context
    logger = structlog.get_logger()
    logger = logger.bind(service=service_name)
    
    return logger


def get_logger(name: str = None, **context) -> structlog.BoundLogger:
    """Get a logger with optional context."""
    logger = structlog.get_logger(name)
    if context:
        logger = logger.bind(**context)
    return logger


class CorrelationIdFilter(logging.Filter):
    """Filter to add correlation ID to log records."""
    
    def filter(self, record):
        # Add correlation ID from context if available
        if not hasattr(record, 'correlation_id'):
            record.correlation_id = getattr(self, '_correlation_id', 'unknown')
        return True
    
    def set_correlation_id(self, correlation_id: str):
        """Set correlation ID for this filter."""
        self._correlation_id = correlation_id


class RequestLoggingMiddleware:
    """Middleware for logging HTTP requests."""
    
    def __init__(self, app, service_name: str):
        self.app = app
        self.logger = get_logger("http", service=service_name)
    
    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            # Extract request info
            method = scope.get("method", "UNKNOWN")
            path = scope.get("path", "/")
            
            # Log request start
            self.logger.info(
                "Request started",
                method=method,
                path=path,
                client=scope.get("client")
            )
            
            # Process request
            await self.app(scope, receive, send)
            
            # Note: Response logging would require more complex implementation
            # to capture response status and timing
        else:
            await self.app(scope, receive, send)

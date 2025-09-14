import sys
import os

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from shared.messaging import EventPublisher


class OrderService:
    """Service for order management operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("order-service")


class CartService:
    """Service for cart management operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("order-service")


class PaymentService:
    """Service for payment processing operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("order-service")

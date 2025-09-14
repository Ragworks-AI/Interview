from pydantic import BaseModel
from typing import Any, Dict, Optional
from datetime import datetime
from enum import Enum
import uuid


class EventType(str, Enum):
    """Event types for inter-service communication."""
    
    # User events
    USER_REGISTERED = "user.registered"
    USER_UPDATED = "user.updated"
    USER_DELETED = "user.deleted"
    
    # Product events
    PRODUCT_CREATED = "product.created"
    PRODUCT_UPDATED = "product.updated"
    PRODUCT_DELETED = "product.deleted"
    INVENTORY_UPDATED = "product.inventory.updated"
    INVENTORY_RESERVED = "product.inventory.reserved"
    INVENTORY_RELEASED = "product.inventory.released"
    
    # Order events
    ORDER_CREATED = "order.created"
    ORDER_UPDATED = "order.updated"
    ORDER_CANCELLED = "order.cancelled"
    ORDER_PAYMENT_INITIATED = "order.payment.initiated"
    ORDER_PAYMENT_COMPLETED = "order.payment.completed"
    ORDER_PAYMENT_FAILED = "order.payment.failed"
    ORDER_FULFILLED = "order.fulfilled"
    
    # Cart events
    CART_ITEM_ADDED = "cart.item.added"
    CART_ITEM_REMOVED = "cart.item.removed"
    CART_CLEARED = "cart.cleared"


class Event(BaseModel):
    """Base event model for inter-service communication."""
    
    id: str = None
    event_type: EventType
    source_service: str
    correlation_id: Optional[str] = None
    user_id: Optional[str] = None
    payload: Dict[str, Any]
    timestamp: datetime = None
    version: str = "1.0"
    
    def __init__(self, **data):
        if data.get("id") is None:
            data["id"] = str(uuid.uuid4())
        if data.get("timestamp") is None:
            data["timestamp"] = datetime.utcnow()
        super().__init__(**data)


# Specific event payloads
class UserRegisteredPayload(BaseModel):
    """Payload for user registration event."""
    user_id: str
    email: str
    username: str


class ProductCreatedPayload(BaseModel):
    """Payload for product creation event."""
    product_id: str
    name: str
    price: float
    category: str


class InventoryUpdatedPayload(BaseModel):
    """Payload for inventory update event."""
    product_id: str
    quantity: int
    operation: str  # "add", "subtract", "set"


class OrderCreatedPayload(BaseModel):
    """Payload for order creation event."""
    order_id: str
    user_id: str
    items: list
    total_amount: float
    status: str


class PaymentProcessedPayload(BaseModel):
    """Payload for payment processing event."""
    order_id: str
    payment_id: str
    amount: float
    status: str  # "completed", "failed"

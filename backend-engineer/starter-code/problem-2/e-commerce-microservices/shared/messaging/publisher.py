import asyncio
import logging
from typing import Dict, Any
from .models import Event, EventType
from .rabbitmq import rabbitmq_connection

logger = logging.getLogger(__name__)


class EventPublisher:
    """Event publisher for inter-service communication."""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
    
    async def publish(
        self,
        event_type: EventType,
        payload: Dict[str, Any],
        correlation_id: str = None,
        user_id: str = None
    ):
        """Publish an event asynchronously."""
        if not rabbitmq_connection:
            logger.error("RabbitMQ connection not initialized")
            return
        
        event = Event(
            event_type=event_type,
            source_service=self.service_name,
            payload=payload,
            correlation_id=correlation_id,
            user_id=user_id
        )
        
        try:
            await rabbitmq_connection.async_publish(event)
            logger.info(f"Published {event_type.value} event with ID: {event.id}")
            
        except Exception as e:
            logger.error(f"Failed to publish event {event_type.value}: {e}")
            raise
    
    async def publish_user_registered(self, user_data: Dict[str, Any]):
        """Publish user registration event."""
        await self.publish(
            event_type=EventType.USER_REGISTERED,
            payload=user_data,
            user_id=user_data.get("user_id")
        )
    
    async def publish_product_created(self, product_data: Dict[str, Any]):
        """Publish product creation event."""
        await self.publish(
            event_type=EventType.PRODUCT_CREATED,
            payload=product_data
        )
    
    async def publish_inventory_updated(self, inventory_data: Dict[str, Any]):
        """Publish inventory update event."""
        await self.publish(
            event_type=EventType.INVENTORY_UPDATED,
            payload=inventory_data
        )
    
    async def publish_order_created(self, order_data: Dict[str, Any]):
        """Publish order creation event."""
        await self.publish(
            event_type=EventType.ORDER_CREATED,
            payload=order_data,
            user_id=order_data.get("user_id")
        )
    
    async def publish_payment_processed(self, payment_data: Dict[str, Any]):
        """Publish payment processing event."""
        await self.publish(
            event_type=EventType.ORDER_PAYMENT_COMPLETED if payment_data.get("status") == "completed"
                      else EventType.ORDER_PAYMENT_FAILED,
            payload=payment_data,
            user_id=payment_data.get("user_id")
        )

import asyncio
import logging
from typing import Callable, List
from .models import Event, EventType
from .rabbitmq import rabbitmq_connection

logger = logging.getLogger(__name__)


class EventSubscriber:
    """Event subscriber for inter-service communication."""
    
    def __init__(self, service_name: str):
        self.service_name = service_name
        self.handlers = {}
    
    def subscribe(self, event_types: List[EventType], handler: Callable[[Event], None]):
        """Subscribe to specific event types with a handler."""
        if not rabbitmq_connection:
            logger.error("RabbitMQ connection not initialized")
            return
        
        queue_name = f"{self.service_name}_events"
        event_type_values = [event_type.value for event_type in event_types]
        
        try:
            rabbitmq_connection.subscribe_to_event(
                event_types=event_type_values,
                queue_name=queue_name,
                callback=handler
            )
            
            for event_type in event_types:
                self.handlers[event_type] = handler
            
            logger.info(f"Subscribed to events: {event_type_values}")
            
        except Exception as e:
            logger.error(f"Failed to subscribe to events: {e}")
            raise
    
    def start_consuming(self):
        """Start consuming events (blocking operation)."""
        if not rabbitmq_connection:
            logger.error("RabbitMQ connection not initialized")
            return
        
        try:
            rabbitmq_connection.start_consuming()
        except KeyboardInterrupt:
            logger.info("Stopping event consumption...")
            rabbitmq_connection.stop_consuming()
        except Exception as e:
            logger.error(f"Error during event consumption: {e}")
            raise
    
    def stop_consuming(self):
        """Stop consuming events."""
        if rabbitmq_connection:
            rabbitmq_connection.stop_consuming()


def create_event_handler(service_name: str):
    """Factory function to create event handlers."""
    
    def handle_user_events(event: Event):
        """Handle user-related events."""
        logger.info(f"{service_name} received user event: {event.event_type}")
        
        if event.event_type == EventType.USER_REGISTERED:
            # Handle user registration
            pass
        elif event.event_type == EventType.USER_UPDATED:
            # Handle user update
            pass
        elif event.event_type == EventType.USER_DELETED:
            # Handle user deletion
            pass
    
    def handle_product_events(event: Event):
        """Handle product-related events."""
        logger.info(f"{service_name} received product event: {event.event_type}")
        
        if event.event_type == EventType.PRODUCT_CREATED:
            # Handle product creation
            pass
        elif event.event_type == EventType.INVENTORY_UPDATED:
            # Handle inventory updates
            pass
    
    def handle_order_events(event: Event):
        """Handle order-related events."""
        logger.info(f"{service_name} received order event: {event.event_type}")
        
        if event.event_type == EventType.ORDER_CREATED:
            # Handle order creation
            pass
        elif event.event_type == EventType.ORDER_PAYMENT_COMPLETED:
            # Handle successful payment
            pass
        elif event.event_type == EventType.ORDER_PAYMENT_FAILED:
            # Handle failed payment
            pass
    
    return handle_user_events, handle_product_events, handle_order_events

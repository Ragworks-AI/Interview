import pika
import asyncio
import json
import logging
from typing import Callable, Dict, Any
from concurrent.futures import ThreadPoolExecutor
import os
from .models import Event


logger = logging.getLogger(__name__)


class RabbitMQConnection:
    """RabbitMQ connection and channel management."""
    
    def __init__(self, connection_url: str = None):
        self.connection_url = connection_url or os.getenv("RABBITMQ_URL")
        self.connection = None
        self.channel = None
        self.executor = ThreadPoolExecutor(max_workers=10)
        self._callbacks: Dict[str, Callable] = {}
        
        if not self.connection_url:
            raise ValueError("RABBITMQ_URL environment variable is required")
    
    def connect(self):
        """Establish connection to RabbitMQ."""
        try:
            parameters = pika.URLParameters(self.connection_url)
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare exchanges
            self.channel.exchange_declare(
                exchange='events',
                exchange_type='topic',
                durable=True
            )
            
            logger.info("Connected to RabbitMQ")
            
        except Exception as e:
            logger.error(f"Failed to connect to RabbitMQ: {e}")
            raise
    
    def disconnect(self):
        """Close connection to RabbitMQ."""
        if self.connection and not self.connection.is_closed:
            self.connection.close()
            logger.info("Disconnected from RabbitMQ")
    
    def publish_event(self, event: Event, routing_key: str = None):
        """Publish an event to RabbitMQ."""
        if not self.channel:
            self.connect()
        
        routing_key = routing_key or event.event_type.value
        
        try:
            self.channel.basic_publish(
                exchange='events',
                routing_key=routing_key,
                body=event.json(),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                    correlation_id=event.correlation_id,
                    message_id=event.id,
                    timestamp=int(event.timestamp.timestamp())
                )
            )
            logger.info(f"Published event: {event.event_type} with ID: {event.id}")
            
        except Exception as e:
            logger.error(f"Failed to publish event: {e}")
            raise
    
    def subscribe_to_event(self, event_types: list, queue_name: str, callback: Callable):
        """Subscribe to specific event types."""
        if not self.channel:
            self.connect()
        
        # Declare queue
        self.channel.queue_declare(queue=queue_name, durable=True)
        
        # Bind queue to exchange for each event type
        for event_type in event_types:
            self.channel.queue_bind(
                exchange='events',
                queue=queue_name,
                routing_key=event_type
            )
        
        # Set up consumer
        def wrapper(ch, method, properties, body):
            try:
                event_data = json.loads(body)
                event = Event(**event_data)
                callback(event)
                ch.basic_ack(delivery_tag=method.delivery_tag)
                
            except Exception as e:
                logger.error(f"Error processing event: {e}")
                ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        
        self.channel.basic_consume(
            queue=queue_name,
            on_message_callback=wrapper
        )
        
        logger.info(f"Subscribed to events: {event_types} on queue: {queue_name}")
    
    def start_consuming(self):
        """Start consuming messages (blocking operation)."""
        if not self.channel:
            self.connect()
        
        logger.info("Starting to consume messages...")
        self.channel.start_consuming()
    
    def stop_consuming(self):
        """Stop consuming messages."""
        if self.channel:
            self.channel.stop_consuming()
    
    async def async_publish(self, event: Event, routing_key: str = None):
        """Async wrapper for publishing events."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor, 
            self.publish_event, 
            event, 
            routing_key
        )


# Global RabbitMQ connection instance
rabbitmq_connection: RabbitMQConnection = None


def initialize_rabbitmq(connection_url: str = None):
    """Initialize the global RabbitMQ connection."""
    global rabbitmq_connection
    rabbitmq_connection = RabbitMQConnection(connection_url)
    rabbitmq_connection.connect()

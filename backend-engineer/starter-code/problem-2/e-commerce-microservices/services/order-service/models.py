import sys
import os
from decimal import Decimal
from enum import Enum

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from sqlalchemy import String, Boolean, Text, Numeric, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from uuid import uuid4
from shared.database.models import TimestampedModel


class OrderStatus(str, Enum):
    """Order status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentStatus(str, Enum):
    """Payment status enumeration."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class Order(TimestampedModel):
    """Order model."""
    
    __tablename__ = "orders"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True
    )
    status: Mapped[OrderStatus] = mapped_column(
        String(20),
        default=OrderStatus.PENDING,
        nullable=False,
        index=True
    )
    total_amount: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    shipping_address: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    payment_status: Mapped[PaymentStatus] = mapped_column(
        String(20),
        default=PaymentStatus.PENDING,
        nullable=False
    )
    
    # Relationship to order items
    items: Mapped[list["OrderItem"]] = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )


class OrderItem(TimestampedModel):
    """Order item model."""
    
    __tablename__ = "order_items"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    order_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("orders.id"),
        nullable=False
    )
    product_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False
    )
    
    # Relationship to order
    order: Mapped["Order"] = relationship(
        "Order",
        back_populates="items"
    )


class Cart(TimestampedModel):
    """Shopping cart model."""
    
    __tablename__ = "carts"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36),
        unique=True,
        nullable=False,
        index=True
    )
    
    # Relationship to cart items
    items: Mapped[list["CartItem"]] = relationship(
        "CartItem",
        back_populates="cart",
        cascade="all, delete-orphan"
    )


class CartItem(TimestampedModel):
    """Cart item model."""
    
    __tablename__ = "cart_items"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    cart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("carts.id"),
        nullable=False
    )
    product_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    
    # Relationship to cart
    cart: Mapped["Cart"] = relationship(
        "Cart",
        back_populates="items"
    )

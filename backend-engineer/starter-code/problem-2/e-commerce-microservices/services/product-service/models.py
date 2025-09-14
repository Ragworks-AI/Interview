import sys
import os
from decimal import Decimal

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from sqlalchemy import String, Boolean, Text, Numeric, Integer, Index, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import TSVECTOR
from uuid import uuid4
from shared.database.models import TimestampedModel


class Product(TimestampedModel):
    """Product model."""
    
    __tablename__ = "products"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=True
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2),
        nullable=False,
        index=True
    )
    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )
    brand: Mapped[str] = mapped_column(
        String(100),
        nullable=True,
        index=True
    )
    sku: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        index=True
    )
    
    # Search vector for full-text search
    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        nullable=True
    )
    
    # Product attributes (JSON)
    attributes: Mapped[dict] = mapped_column(
        JSON,
        nullable=True,
        default={}
    )
    
    # Relationship to inventory
    inventory: Mapped["Inventory"] = relationship(
        "Inventory",
        back_populates="product",
        uselist=False,
        cascade="all, delete-orphan"
    )

    # Add full-text search index
    __table_args__ = (
        Index('ix_products_search', 'search_vector', postgresql_using='gin'),
        Index('ix_products_category_brand', 'category', 'brand'),
        Index('ix_products_price_category', 'price', 'category'),
    )


class Inventory(TimestampedModel):
    """Inventory model."""
    
    __tablename__ = "inventory"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    product_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        unique=True,
        index=True
    )
    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        index=True
    )
    reserved_quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )
    reorder_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=10
    )
    max_stock_level: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=1000
    )
    
    @property
    def available_quantity(self) -> int:
        """Calculate available quantity (total - reserved)."""
        return max(0, self.quantity - self.reserved_quantity)
    
    @property
    def is_low_stock(self) -> bool:
        """Check if inventory is below reorder level."""
        return self.available_quantity <= self.reorder_level
    
    @property
    def is_in_stock(self) -> bool:
        """Check if product is in stock."""
        return self.available_quantity > 0
    
    # Relationship to product
    product: Mapped["Product"] = relationship(
        "Product",
        back_populates="inventory"
    )


class ProductCategory(TimestampedModel):
    """Product category model."""
    
    __tablename__ = "product_categories"
    
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )
    description: Mapped[str] = mapped_column(
        Text,
        nullable=True
    )
    parent_category_id: Mapped[str] = mapped_column(
        String(36),
        nullable=True,
        index=True
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )
    
    # Self-referential relationship for parent/child categories
    parent_category: Mapped["ProductCategory"] = relationship(
        "ProductCategory",
        remote_side="ProductCategory.id",
        back_populates="subcategories"
    )
    subcategories: Mapped[list["ProductCategory"]] = relationship(
        "ProductCategory",
        back_populates="parent_category"
    )

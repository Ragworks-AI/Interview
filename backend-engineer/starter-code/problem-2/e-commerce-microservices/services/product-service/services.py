import sys
import os
import math
from typing import Optional, List, Tuple
from sqlalchemy import select, func, text, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from fastapi import HTTPException, status
from shared.messaging import EventPublisher, EventType

from models import Product, Inventory, ProductCategory
from schemas import (
    ProductCreateRequest, ProductUpdateRequest, ProductSearchRequest,
    InventoryUpdateRequest, InventoryReservationRequest
)


class ProductService:
    """Service for product management operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("product-service")
    
    async def create_product(self, product_data: ProductCreateRequest, db: AsyncSession) -> Product:
        """Create a new product."""
        # Check if SKU already exists
        existing_product = await db.execute(
            select(Product).where(Product.sku == product_data.sku)
        )
        if existing_product.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product with this SKU already exists"
            )
        
        # Create product
        product = Product(
            name=product_data.name,
            description=product_data.description,
            price=product_data.price,
            category=product_data.category,
            brand=product_data.brand,
            sku=product_data.sku,
            attributes=product_data.attributes or {},
            is_active=True
        )
        
        db.add(product)
        await db.commit()
        await db.refresh(product)
        
        # Create initial inventory record
        inventory = Inventory(
            product_id=product.id,
            quantity=0,
            reserved_quantity=0,
            reorder_level=10,
            max_stock_level=1000
        )
        
        db.add(inventory)
        await db.commit()
        
        # Update search vector
        await self._update_search_vector(product, db)
        
        # Publish product creation event
        await self.event_publisher.publish_product_created({
            "product_id": product.id,
            "name": product.name,
            "price": float(product.price),
            "category": product.category
        })
        
        return product
    
    async def get_product_by_id(self, product_id: str, db: AsyncSession) -> Optional[Product]:
        """Get product by ID."""
        result = await db.execute(
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.id == product_id, Product.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def get_product_by_sku(self, sku: str, db: AsyncSession) -> Optional[Product]:
        """Get product by SKU."""
        result = await db.execute(
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.sku == sku, Product.is_active == True)
        )
        return result.scalar_one_or_none()
    
    async def update_product(
        self, 
        product_id: str, 
        product_data: ProductUpdateRequest, 
        db: AsyncSession
    ) -> Product:
        """Update product."""
        product = await self.get_product_by_id(product_id, db)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        # Update fields
        if product_data.name is not None:
            product.name = product_data.name
        if product_data.description is not None:
            product.description = product_data.description
        if product_data.price is not None:
            product.price = product_data.price
        if product_data.category is not None:
            product.category = product_data.category
        if product_data.brand is not None:
            product.brand = product_data.brand
        if product_data.is_active is not None:
            product.is_active = product_data.is_active
        if product_data.attributes is not None:
            product.attributes = product_data.attributes
        
        await db.commit()
        await db.refresh(product)
        
        # Update search vector
        await self._update_search_vector(product, db)
        
        return product
    
    async def search_products(
        self, 
        search_params: ProductSearchRequest, 
        db: AsyncSession
    ) -> Tuple[List[Product], int]:
        """Search products with filters and pagination."""
        # Build base query
        query = (
            select(Product)
            .options(selectinload(Product.inventory))
            .where(Product.is_active == True)
        )
        
        # Apply filters
        conditions = []
        
        if search_params.query:
            # Full-text search
            conditions.append(
                text("search_vector @@ plainto_tsquery(:query)")
            )
        
        if search_params.category:
            conditions.append(Product.category == search_params.category)
        
        if search_params.brand:
            conditions.append(Product.brand == search_params.brand)
        
        if search_params.min_price:
            conditions.append(Product.price >= search_params.min_price)
        
        if search_params.max_price:
            conditions.append(Product.price <= search_params.max_price)
        
        if search_params.in_stock_only:
            conditions.append(
                select(Inventory.available_quantity)
                .where(Inventory.product_id == Product.id)
                .scalar_subquery() > 0
            )
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        if search_params.query:
            # Bind query parameter for count query
            total_result = await db.execute(
                count_query, 
                {"query": search_params.query}
            )
        else:
            total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Apply pagination
        offset = (search_params.page - 1) * search_params.page_size
        query = query.offset(offset).limit(search_params.page_size)
        
        # Execute query
        if search_params.query:
            result = await db.execute(query, {"query": search_params.query})
        else:
            result = await db.execute(query)
        
        products = result.scalars().all()
        
        return list(products), total
    
    async def get_categories(self, db: AsyncSession) -> List[ProductCategory]:
        """Get all active categories."""
        result = await db.execute(
            select(ProductCategory).where(ProductCategory.is_active == True)
        )
        return list(result.scalars().all())
    
    async def _update_search_vector(self, product: Product, db: AsyncSession):
        """Update product search vector."""
        search_text = f"{product.name} {product.description or ''} {product.category} {product.brand or ''}"
        
        await db.execute(
            text(
                "UPDATE products SET search_vector = to_tsvector('english', :search_text) "
                "WHERE id = :product_id"
            ),
            {"search_text": search_text, "product_id": product.id}
        )
        await db.commit()


class InventoryService:
    """Service for inventory management operations."""
    
    def __init__(self):
        self.event_publisher = EventPublisher("product-service")
    
    async def get_inventory(self, product_id: str, db: AsyncSession) -> Optional[Inventory]:
        """Get inventory for a product."""
        result = await db.execute(
            select(Inventory).where(Inventory.product_id == product_id)
        )
        return result.scalar_one_or_none()
    
    async def update_inventory(
        self, 
        product_id: str, 
        inventory_data: InventoryUpdateRequest, 
        db: AsyncSession
    ) -> Inventory:
        """Update inventory."""
        inventory = await self.get_inventory(product_id, db)
        
        if not inventory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory not found for product"
            )
        
        old_quantity = inventory.quantity
        
        # Update fields
        if inventory_data.quantity is not None:
            inventory.quantity = inventory_data.quantity
        if inventory_data.reorder_level is not None:
            inventory.reorder_level = inventory_data.reorder_level
        if inventory_data.max_stock_level is not None:
            inventory.max_stock_level = inventory_data.max_stock_level
        
        await db.commit()
        await db.refresh(inventory)
        
        # Publish inventory update event if quantity changed
        if inventory_data.quantity is not None and old_quantity != inventory.quantity:
            await self.event_publisher.publish_inventory_updated({
                "product_id": product_id,
                "old_quantity": old_quantity,
                "new_quantity": inventory.quantity,
                "operation": "set"
            })
        
        return inventory
    
    async def reserve_inventory(
        self, 
        product_id: str, 
        reservation_data: InventoryReservationRequest, 
        db: AsyncSession
    ) -> dict:
        """Reserve inventory for an order."""
        inventory = await self.get_inventory(product_id, db)
        
        if not inventory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory not found for product"
            )
        
        available_quantity = inventory.available_quantity
        
        if available_quantity < reservation_data.quantity:
            return {
                "success": False,
                "reserved_quantity": 0,
                "available_quantity": available_quantity,
                "message": f"Insufficient inventory. Available: {available_quantity}, Requested: {reservation_data.quantity}"
            }
        
        # Reserve inventory
        inventory.reserved_quantity += reservation_data.quantity
        
        await db.commit()
        await db.refresh(inventory)
        
        # Publish inventory reservation event
        await self.event_publisher.publish(
            EventType.INVENTORY_RESERVED,
            {
                "product_id": product_id,
                "reserved_quantity": reservation_data.quantity,
                "order_id": reservation_data.order_id,
                "available_quantity": inventory.available_quantity
            }
        )
        
        return {
            "success": True,
            "reserved_quantity": reservation_data.quantity,
            "available_quantity": inventory.available_quantity,
            "message": "Inventory reserved successfully"
        }
    
    async def release_inventory(
        self, 
        product_id: str, 
        quantity: int, 
        db: AsyncSession
    ) -> bool:
        """Release reserved inventory."""
        inventory = await self.get_inventory(product_id, db)
        
        if not inventory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory not found for product"
            )
        
        # Release inventory
        release_quantity = min(quantity, inventory.reserved_quantity)
        inventory.reserved_quantity -= release_quantity
        
        await db.commit()
        
        # Publish inventory release event
        await self.event_publisher.publish(
            EventType.INVENTORY_RELEASED,
            {
                "product_id": product_id,
                "released_quantity": release_quantity,
                "available_quantity": inventory.available_quantity
            }
        )
        
        return True
    
    async def confirm_inventory_sale(
        self, 
        product_id: str, 
        quantity: int, 
        db: AsyncSession
    ) -> bool:
        """Confirm sale and reduce actual inventory."""
        inventory = await self.get_inventory(product_id, db)
        
        if not inventory:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Inventory not found for product"
            )
        
        # Reduce both reserved and actual quantity
        reduce_quantity = min(quantity, inventory.reserved_quantity)
        inventory.reserved_quantity -= reduce_quantity
        inventory.quantity -= reduce_quantity
        
        await db.commit()
        
        # Publish inventory update event
        await self.event_publisher.publish_inventory_updated({
            "product_id": product_id,
            "quantity": inventory.quantity,
            "operation": "subtract"
        })
        
        return True

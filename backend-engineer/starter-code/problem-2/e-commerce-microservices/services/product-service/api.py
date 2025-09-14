import sys
import os
import math
from typing import List, Optional

# Add shared modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), '../../'))

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from shared.database import get_database_session
from shared.auth import get_current_user, UserClaims
from services import ProductService, InventoryService
from schemas import (
    ProductCreateRequest, ProductResponse, ProductUpdateRequest,
    ProductSearchRequest, ProductSearchResponse, ProductWithInventoryResponse,
    InventoryUpdateRequest, InventoryResponse, InventoryReservationRequest,
    InventoryReservationResponse, CategoryResponse
)

# Initialize services
product_service = ProductService()
inventory_service = InventoryService()

# Create routers
products_router = APIRouter()
inventory_router = APIRouter()


@products_router.post("/", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreateRequest,
    current_user: UserClaims = Depends(get_current_user),  # Admin only in production
    db: AsyncSession = Depends(get_database_session)
):
    """Create a new product."""
    try:
        product = await product_service.create_product(product_data, db)
        return ProductResponse.from_orm(product)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create product: {str(e)}"
        )


@products_router.get("/search", response_model=ProductSearchResponse)
async def search_products(
    query: Optional[str] = Query(None, description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    brand: Optional[str] = Query(None, description="Filter by brand"),
    min_price: Optional[float] = Query(None, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, description="Maximum price filter"),
    in_stock_only: bool = Query(False, description="Only show products in stock"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: AsyncSession = Depends(get_database_session)
):
    """Search products with filters and pagination."""
    search_params = ProductSearchRequest(
        query=query,
        category=category,
        brand=brand,
        min_price=min_price,
        max_price=max_price,
        in_stock_only=in_stock_only,
        page=page,
        page_size=page_size
    )
    
    products, total = await product_service.search_products(search_params, db)
    
    # Convert to response format with inventory info
    product_responses = []
    for product in products:
        product_data = {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "category": product.category,
            "brand": product.brand,
            "sku": product.sku,
            "is_active": product.is_active,
            "attributes": product.attributes,
            "available_quantity": product.inventory.available_quantity if product.inventory else 0,
            "is_in_stock": product.inventory.is_in_stock if product.inventory else False,
            "created_at": product.created_at,
            "updated_at": product.updated_at
        }
        product_responses.append(ProductWithInventoryResponse(**product_data))
    
    total_pages = math.ceil(total / page_size)
    
    return ProductSearchResponse(
        products=product_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@products_router.get("/categories", response_model=List[CategoryResponse])
async def get_categories(
    db: AsyncSession = Depends(get_database_session)
):
    """Get all product categories."""
    categories = await product_service.get_categories(db)
    return [CategoryResponse.from_orm(cat) for cat in categories]


@products_router.get("/{product_id}", response_model=ProductWithInventoryResponse)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_database_session)
):
    """Get product by ID with inventory information."""
    product = await product_service.get_product_by_id(product_id, db)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return ProductWithInventoryResponse(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        category=product.category,
        brand=product.brand,
        sku=product.sku,
        is_active=product.is_active,
        attributes=product.attributes,
        available_quantity=product.inventory.available_quantity if product.inventory else 0,
        is_in_stock=product.inventory.is_in_stock if product.inventory else False,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


@products_router.get("/sku/{sku}", response_model=ProductWithInventoryResponse)
async def get_product_by_sku(
    sku: str,
    db: AsyncSession = Depends(get_database_session)
):
    """Get product by SKU with inventory information."""
    product = await product_service.get_product_by_sku(sku, db)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    return ProductWithInventoryResponse(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        category=product.category,
        brand=product.brand,
        sku=product.sku,
        is_active=product.is_active,
        attributes=product.attributes,
        available_quantity=product.inventory.available_quantity if product.inventory else 0,
        is_in_stock=product.inventory.is_in_stock if product.inventory else False,
        created_at=product.created_at,
        updated_at=product.updated_at
    )


@products_router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product_data: ProductUpdateRequest,
    current_user: UserClaims = Depends(get_current_user),  # Admin only in production
    db: AsyncSession = Depends(get_database_session)
):
    """Update product."""
    product = await product_service.update_product(product_id, product_data, db)
    return ProductResponse.from_orm(product)


# Inventory routes
@inventory_router.get("/{product_id}", response_model=InventoryResponse)
async def get_inventory(
    product_id: str,
    db: AsyncSession = Depends(get_database_session)
):
    """Get inventory for a product."""
    inventory = await inventory_service.get_inventory(product_id, db)
    
    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory not found for product"
        )
    
    return InventoryResponse(
        id=inventory.id,
        product_id=inventory.product_id,
        quantity=inventory.quantity,
        reserved_quantity=inventory.reserved_quantity,
        available_quantity=inventory.available_quantity,
        reorder_level=inventory.reorder_level,
        max_stock_level=inventory.max_stock_level,
        is_low_stock=inventory.is_low_stock,
        is_in_stock=inventory.is_in_stock,
        created_at=inventory.created_at,
        updated_at=inventory.updated_at
    )


@inventory_router.put("/{product_id}", response_model=InventoryResponse)
async def update_inventory(
    product_id: str,
    inventory_data: InventoryUpdateRequest,
    current_user: UserClaims = Depends(get_current_user),  # Admin only in production
    db: AsyncSession = Depends(get_database_session)
):
    """Update inventory for a product."""
    inventory = await inventory_service.update_inventory(product_id, inventory_data, db)
    
    return InventoryResponse(
        id=inventory.id,
        product_id=inventory.product_id,
        quantity=inventory.quantity,
        reserved_quantity=inventory.reserved_quantity,
        available_quantity=inventory.available_quantity,
        reorder_level=inventory.reorder_level,
        max_stock_level=inventory.max_stock_level,
        is_low_stock=inventory.is_low_stock,
        is_in_stock=inventory.is_in_stock,
        created_at=inventory.created_at,
        updated_at=inventory.updated_at
    )


@inventory_router.post("/{product_id}/reserve", response_model=InventoryReservationResponse)
async def reserve_inventory(
    product_id: str,
    reservation_data: InventoryReservationRequest,
    current_user: UserClaims = Depends(get_current_user),  # For order service calls
    db: AsyncSession = Depends(get_database_session)
):
    """Reserve inventory for an order."""
    result = await inventory_service.reserve_inventory(product_id, reservation_data, db)
    
    return InventoryReservationResponse(
        success=result["success"],
        reserved_quantity=result["reserved_quantity"],
        available_quantity=result["available_quantity"],
        message=result["message"]
    )


@inventory_router.post("/{product_id}/release")
async def release_inventory(
    product_id: str,
    quantity: int,
    current_user: UserClaims = Depends(get_current_user),  # For order service calls
    db: AsyncSession = Depends(get_database_session)
):
    """Release reserved inventory."""
    success = await inventory_service.release_inventory(product_id, quantity, db)
    
    if success:
        return {"message": "Inventory released successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to release inventory"
        )


@inventory_router.post("/{product_id}/confirm-sale")
async def confirm_inventory_sale(
    product_id: str,
    quantity: int,
    current_user: UserClaims = Depends(get_current_user),  # For order service calls
    db: AsyncSession = Depends(get_database_session)
):
    """Confirm sale and reduce actual inventory."""
    success = await inventory_service.confirm_inventory_sale(product_id, quantity, db)
    
    if success:
        return {"message": "Sale confirmed and inventory updated"}
    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to confirm sale"
        )

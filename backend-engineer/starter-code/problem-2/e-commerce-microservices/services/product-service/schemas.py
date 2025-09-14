from pydantic import BaseModel, validator
from typing import Optional, Dict, Any, List
from datetime import datetime
from decimal import Decimal


class ProductCreateRequest(BaseModel):
    """Request schema for product creation."""
    name: str
    description: Optional[str] = None
    price: Decimal
    category: str
    brand: Optional[str] = None
    sku: str
    attributes: Optional[Dict[str, Any]] = {}
    
    @validator('price')
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Price must be positive')
        return v
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Product name cannot be empty')
        return v.strip()


class ProductUpdateRequest(BaseModel):
    """Request schema for product updates."""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    is_active: Optional[bool] = None
    attributes: Optional[Dict[str, Any]] = None
    
    @validator('price')
    def price_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Price must be positive')
        return v


class ProductResponse(BaseModel):
    """Response schema for product data."""
    id: str
    name: str
    description: Optional[str] = None
    price: Decimal
    category: str
    brand: Optional[str] = None
    sku: str
    is_active: bool
    attributes: Dict[str, Any]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProductWithInventoryResponse(BaseModel):
    """Response schema for product with inventory."""
    id: str
    name: str
    description: Optional[str] = None
    price: Decimal
    category: str
    brand: Optional[str] = None
    sku: str
    is_active: bool
    attributes: Dict[str, Any]
    available_quantity: int
    is_in_stock: bool
    created_at: datetime
    updated_at: datetime


class ProductSearchRequest(BaseModel):
    """Request schema for product search."""
    query: Optional[str] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    min_price: Optional[Decimal] = None
    max_price: Optional[Decimal] = None
    in_stock_only: bool = False
    page: int = 1
    page_size: int = 20
    
    @validator('page')
    def page_must_be_positive(cls, v):
        if v < 1:
            raise ValueError('Page must be >= 1')
        return v
    
    @validator('page_size')
    def page_size_must_be_valid(cls, v):
        if v < 1 or v > 100:
            raise ValueError('Page size must be between 1 and 100')
        return v


class ProductSearchResponse(BaseModel):
    """Response schema for product search results."""
    products: List[ProductWithInventoryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class InventoryUpdateRequest(BaseModel):
    """Request schema for inventory updates."""
    quantity: Optional[int] = None
    reorder_level: Optional[int] = None
    max_stock_level: Optional[int] = None
    
    @validator('quantity')
    def quantity_must_be_non_negative(cls, v):
        if v is not None and v < 0:
            raise ValueError('Quantity cannot be negative')
        return v


class InventoryResponse(BaseModel):
    """Response schema for inventory data."""
    id: str
    product_id: str
    quantity: int
    reserved_quantity: int
    available_quantity: int
    reorder_level: int
    max_stock_level: int
    is_low_stock: bool
    is_in_stock: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class InventoryReservationRequest(BaseModel):
    """Request schema for inventory reservation."""
    quantity: int
    order_id: Optional[str] = None
    
    @validator('quantity')
    def quantity_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Quantity must be positive')
        return v


class InventoryReservationResponse(BaseModel):
    """Response schema for inventory reservation."""
    success: bool
    reserved_quantity: int
    available_quantity: int
    message: str


class CategoryResponse(BaseModel):
    """Response schema for product category."""
    id: str
    name: str
    description: Optional[str] = None
    parent_category_id: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

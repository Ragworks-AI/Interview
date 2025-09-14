"""
Baseline API Endpoints - Intentionally Slow for Performance Testing

These endpoints demonstrate common performance problems:
- N+1 queries
- Missing database indexes  
- Inefficient joins
- No caching
- Sequential operations
- Heavy computations in request loop
- Large result sets without pagination
"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func, text
from app.database import get_slow_db, QueryTimer
from app.models import Product, Category, User, Order, OrderItem, Review, ProductView
from typing import List, Optional
import time
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/v1/baseline", tags=["Baseline - Slow Endpoints"])

@router.get("/products/search")
def search_products_slow(
    query: Optional[str] = Query(None, description="Search term"),
    category: Optional[str] = Query(None, description="Category filter"),
    brand: Optional[str] = Query(None, description="Brand filter"),
    min_price: Optional[float] = Query(None, description="Minimum price"),
    max_price: Optional[float] = Query(None, description="Maximum price"),
    sort_by: Optional[str] = Query("name", description="Sort field"),
    db: Session = Depends(get_slow_db)
):
    """
    🐌 SLOW Product Search API
    
    Performance Problems:
    - Full text search without indexes
    - No pagination (returns ALL results)
    - N+1 queries for category/reviews
    - Multiple sequential queries
    - No caching
    """
    
    with QueryTimer("product_search_slow"):
        # Problem 1: Start with all products (no early filtering)
        products_query = db.query(Product).filter(Product.is_active == True)
        
        # Problem 2: Sequential text search without indexes
        if query:
            time.sleep(0.1)  # Simulate slow full-text search
            products_query = products_query.filter(
                or_(
                    Product.name.ilike(f"%{query}%"),
                    Product.description.ilike(f"%{query}%")
                )
            )
        
        # Problem 3: Multiple sequential database calls instead of joins
        if category:
            category_obj = db.query(Category).filter(Category.name.ilike(f"%{category}%")).first()
            if category_obj:
                products_query = products_query.filter(Product.category_id == category_obj.id)
        
        if brand:
            products_query = products_query.filter(Product.brand.ilike(f"%{brand}%"))
            
        if min_price:
            products_query = products_query.filter(Product.price >= min_price)
            
        if max_price:
            products_query = products_query.filter(Product.price <= max_price)
        
        # Problem 4: No pagination - fetch ALL results
        products = products_query.all()
        
        # Problem 5: N+1 query problem - fetch category for each product
        result = []
        for product in products:
            # Each iteration makes a separate database query
            product_dict = {
                "id": product.id,
                "name": product.name,
                "price": float(product.price),
                "brand": product.brand,
                "rating": float(product.rating or 0),
                "stock_quantity": product.stock_quantity,
                "category": None,
                "review_count": 0,
                "recent_reviews": []
            }
            
            # N+1 problem: Individual query per product for category
            if product.category_id:
                category = db.query(Category).filter(Category.id == product.category_id).first()
                if category:
                    product_dict["category"] = category.name
            
            # N+1 problem: Individual query per product for review count
            review_count = db.query(Review).filter(Review.product_id == product.id).count()
            product_dict["review_count"] = review_count
            
            # N+1 problem: Individual query per product for recent reviews
            recent_reviews = db.query(Review).filter(Review.product_id == product.id)\
                                           .order_by(Review.created_at.desc())\
                                           .limit(3).all()
            
            product_dict["recent_reviews"] = [
                {"rating": r.rating, "comment": r.comment[:100]} 
                for r in recent_reviews
            ]
            
            result.append(product_dict)
        
        # Problem 6: Expensive in-memory sorting instead of database sorting
        if sort_by == "price":
            result.sort(key=lambda x: x["price"])
        elif sort_by == "rating":
            result.sort(key=lambda x: x["rating"], reverse=True)
        elif sort_by == "popularity":
            # Simulate expensive popularity calculation
            time.sleep(0.05)
            result.sort(key=lambda x: x["review_count"], reverse=True)
    
    return {
        "products": result,
        "total_count": len(result),
        "query_time": "Check server logs for timing",
        "performance_issues": [
            "No pagination",
            "N+1 queries for categories and reviews", 
            "Full table scan for text search",
            "In-memory sorting",
            "No caching",
            "Sequential database calls"
        ]
    }

@router.get("/products/{product_id}/analytics")
def get_product_analytics_slow(
    product_id: int,
    days: int = Query(30, description="Number of days for analytics"),
    db: Session = Depends(get_slow_db)
):
    """
    🐌 SLOW Product Analytics API
    
    Performance Problems:
    - Heavy aggregations without proper indexes
    - Multiple complex queries
    - No caching of expensive calculations
    - Large dataset processing in request
    """
    
    with QueryTimer("product_analytics_slow"):
        # Problem 1: Check if product exists (extra query)
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Problem 2: Multiple expensive aggregation queries without indexes
        
        # Slow aggregation 1: Daily views (no proper index on viewed_at)
        daily_views = db.execute(text("""
            SELECT DATE(viewed_at) as date, COUNT(*) as views
            FROM product_views 
            WHERE product_id = :product_id 
            AND viewed_at >= :cutoff_date
            GROUP BY DATE(viewed_at)
            ORDER BY date
        """), {"product_id": product_id, "cutoff_date": cutoff_date}).fetchall()
        
        # Slow aggregation 2: View sources (scanning large table)
        view_sources = db.execute(text("""
            SELECT referrer, COUNT(*) as count
            FROM product_views 
            WHERE product_id = :product_id 
            AND viewed_at >= :cutoff_date
            GROUP BY referrer
            ORDER BY count DESC
        """), {"product_id": product_id, "cutoff_date": cutoff_date}).fetchall()
        
        # Slow aggregation 3: Device analytics (more table scans)
        device_stats = db.execute(text("""
            SELECT 
                device_type,
                COUNT(*) as views,
                AVG(view_duration) as avg_duration
            FROM product_views 
            WHERE product_id = :product_id 
            AND viewed_at >= :cutoff_date
            GROUP BY device_type
        """), {"product_id": product_id, "cutoff_date": cutoff_date}).fetchall()
        
        # Problem 3: Heavy computation in request loop
        revenue_by_day = []
        for i in range(days):
            day = datetime.now() - timedelta(days=i)
            
            # Individual query per day (should be a single aggregation)
            day_revenue = db.execute(text("""
                SELECT COALESCE(SUM(oi.total_price), 0) as revenue
                FROM order_items oi
                JOIN orders o ON oi.order_id = o.id
                WHERE oi.product_id = :product_id 
                AND DATE(o.created_at) = :day
            """), {"product_id": product_id, "day": day.date()}).scalar()
            
            revenue_by_day.append({
                "date": day.strftime("%Y-%m-%d"),
                "revenue": float(day_revenue or 0)
            })
        
        # Problem 4: Expensive competitor analysis (scanning multiple tables)
        time.sleep(0.2)  # Simulate expensive calculation
        
        similar_products = db.execute(text("""
            SELECT p.id, p.name, p.price, p.rating, COUNT(pv.id) as views
            FROM products p
            LEFT JOIN product_views pv ON p.id = pv.product_id
            WHERE p.category_id = (SELECT category_id FROM products WHERE id = :product_id)
            AND p.id != :product_id
            AND pv.viewed_at >= :cutoff_date
            GROUP BY p.id, p.name, p.price, p.rating
            ORDER BY views DESC
            LIMIT 10
        """), {"product_id": product_id, "cutoff_date": cutoff_date}).fetchall()
        
        # Problem 5: More expensive calculations
        conversion_rate = db.execute(text("""
            SELECT 
                COUNT(DISTINCT pv.session_id) as viewers,
                COUNT(DISTINCT o.id) as buyers,
                CASE 
                    WHEN COUNT(DISTINCT pv.session_id) > 0 
                    THEN COUNT(DISTINCT o.id)::FLOAT / COUNT(DISTINCT pv.session_id) 
                    ELSE 0 
                END as conversion_rate
            FROM product_views pv
            LEFT JOIN order_items oi ON oi.product_id = pv.product_id
            LEFT JOIN orders o ON oi.order_id = o.id 
                AND DATE(o.created_at) = DATE(pv.viewed_at)
            WHERE pv.product_id = :product_id
            AND pv.viewed_at >= :cutoff_date
        """), {"product_id": product_id, "cutoff_date": cutoff_date}).fetchone()
    
    return {
        "product_id": product_id,
        "product_name": product.name,
        "analytics_period_days": days,
        "daily_views": [{"date": str(row.date), "views": row.views} for row in daily_views],
        "view_sources": [{"source": row.referrer, "count": row.count} for row in view_sources],
        "device_stats": [
            {
                "device": row.device_type, 
                "views": row.views, 
                "avg_duration": float(row.avg_duration or 0)
            } 
            for row in device_stats
        ],
        "revenue_by_day": revenue_by_day,
        "similar_products": [
            {
                "id": row.id,
                "name": row.name, 
                "price": float(row.price),
                "rating": float(row.rating or 0),
                "views": row.views
            } 
            for row in similar_products
        ],
        "conversion_data": {
            "viewers": conversion_rate.viewers if conversion_rate else 0,
            "buyers": conversion_rate.buyers if conversion_rate else 0,
            "conversion_rate": float(conversion_rate.conversion_rate or 0) if conversion_rate else 0
        },
        "performance_issues": [
            "Multiple expensive aggregation queries",
            "No indexes on date columns",
            "Individual queries in loops",
            "Heavy computation in request",
            "No result caching",
            "Full table scans"
        ]
    }

@router.get("/orders/user/{user_id}")
def get_user_orders_slow(
    user_id: int,
    status: Optional[str] = Query(None, description="Order status filter"),
    db: Session = Depends(get_slow_db)
):
    """
    🐌 SLOW User Orders API
    
    Performance Problems:
    - No pagination for potentially large result sets
    - N+1 queries for order items and products
    - Missing indexes on user_id and status
    - Sequential processing
    """
    
    with QueryTimer("user_orders_slow"):
        # Problem 1: Check user exists (extra query)
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Problem 2: Base query without proper indexing
        orders_query = db.query(Order).filter(Order.user_id == user_id)
        
        if status:
            orders_query = orders_query.filter(Order.status == status)
        
        # Problem 3: No pagination - get all orders
        orders = orders_query.order_by(Order.created_at.desc()).all()
        
        # Problem 4: N+1 queries for order items
        result = []
        for order in orders:
            order_dict = {
                "id": order.id,
                "order_number": order.order_number,
                "total_amount": float(order.total_amount),
                "status": order.status,
                "created_at": order.created_at.isoformat(),
                "items": [],
                "item_count": 0,
                "total_products": 0
            }
            
            # N+1 query: Get items for each order separately
            order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()
            
            total_products = 0
            for item in order_items:
                # N+1 query: Get product details for each item
                product = db.query(Product).filter(Product.id == item.product_id).first()
                
                item_dict = {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": float(item.unit_price),
                    "total_price": float(item.total_price),
                    "product_name": product.name if product else "Unknown",
                    "product_brand": product.brand if product else "Unknown"
                }
                
                order_dict["items"].append(item_dict)
                total_products += item.quantity
            
            order_dict["item_count"] = len(order_items)
            order_dict["total_products"] = total_products
            result.append(order_dict)
    
    return {
        "user_id": user_id,
        "user_email": user.email,
        "orders": result,
        "total_orders": len(result),
        "performance_issues": [
            "No pagination for large result sets",
            "N+1 queries for order items",
            "N+1 queries for product details",
            "Missing indexes on foreign keys", 
            "Sequential processing",
            "No eager loading"
        ]
    }

@router.get("/dashboard/summary")
def get_dashboard_summary_slow(
    days: int = Query(7, description="Number of days for summary"),
    db: Session = Depends(get_slow_db)
):
    """
    🐌 SLOW Dashboard Summary API
    
    Performance Problems:
    - Multiple heavy aggregation queries
    - No caching of dashboard data
    - Processing large datasets in request
    - Missing composite indexes
    """
    
    with QueryTimer("dashboard_summary_slow"):
        cutoff_date = datetime.now() - timedelta(days=days)
        
        # Problem 1: Heavy aggregation without proper indexes
        total_revenue = db.execute(text("""
            SELECT COALESCE(SUM(total_amount), 0) as revenue
            FROM orders 
            WHERE created_at >= :cutoff_date
            AND status IN ('delivered', 'shipped')
        """), {"cutoff_date": cutoff_date}).scalar()
        
        # Problem 2: Another expensive aggregation
        total_orders = db.execute(text("""
            SELECT COUNT(*) as count
            FROM orders 
            WHERE created_at >= :cutoff_date
        """), {"cutoff_date": cutoff_date}).scalar()
        
        # Problem 3: Complex join without proper indexing
        top_products = db.execute(text("""
            SELECT 
                p.id,
                p.name,
                p.brand,
                SUM(oi.quantity) as total_sold,
                SUM(oi.total_price) as total_revenue
            FROM products p
            JOIN order_items oi ON p.id = oi.product_id
            JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= :cutoff_date
            AND o.status IN ('delivered', 'shipped')
            GROUP BY p.id, p.name, p.brand
            ORDER BY total_sold DESC
            LIMIT 10
        """), {"cutoff_date": cutoff_date}).fetchall()
        
        # Problem 4: More expensive queries
        user_registration_stats = db.execute(text("""
            SELECT 
                DATE(created_at) as date,
                COUNT(*) as new_users
            FROM users 
            WHERE created_at >= :cutoff_date
            GROUP BY DATE(created_at)
            ORDER BY date
        """), {"cutoff_date": cutoff_date}).fetchall()
        
        # Problem 5: Very expensive query with multiple joins
        category_performance = db.execute(text("""
            SELECT 
                c.name as category,
                COUNT(DISTINCT p.id) as product_count,
                COUNT(DISTINCT o.id) as order_count,
                SUM(oi.total_price) as revenue,
                AVG(p.rating) as avg_rating
            FROM categories c
            LEFT JOIN products p ON c.id = p.category_id
            LEFT JOIN order_items oi ON p.id = oi.product_id
            LEFT JOIN orders o ON oi.order_id = o.id
            WHERE o.created_at >= :cutoff_date OR o.created_at IS NULL
            GROUP BY c.id, c.name
            ORDER BY revenue DESC NULLS LAST
        """), {"cutoff_date": cutoff_date}).fetchall()
        
        # Problem 6: Simulate additional expensive calculations
        time.sleep(0.3)  # Simulate complex business logic
    
    return {
        "summary_period_days": days,
        "total_revenue": float(total_revenue or 0),
        "total_orders": int(total_orders or 0),
        "avg_order_value": float(total_revenue / max(total_orders, 1)) if total_revenue and total_orders else 0,
        "top_products": [
            {
                "id": row.id,
                "name": row.name,
                "brand": row.brand,
                "units_sold": row.total_sold,
                "revenue": float(row.total_revenue)
            }
            for row in top_products
        ],
        "daily_registrations": [
            {"date": str(row.date), "new_users": row.new_users}
            for row in user_registration_stats
        ],
        "category_performance": [
            {
                "category": row.category,
                "product_count": row.product_count or 0,
                "order_count": row.order_count or 0,
                "revenue": float(row.revenue or 0),
                "avg_rating": float(row.avg_rating or 0)
            }
            for row in category_performance
        ],
        "performance_issues": [
            "Multiple heavy aggregation queries",
            "No result caching",
            "Missing composite indexes",
            "Complex joins without optimization",
            "Processing large datasets in request",
            "No query result pagination"
        ]
    }

#!/usr/bin/env python3
"""
Quick Test Data Population Script

This script creates a reasonable amount of test data to demonstrate 
the performance issues without waiting hours for full data generation.
"""

import sys
import os

# Add app to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from sqlalchemy import create_engine, text
from faker import Faker
import random
from datetime import datetime, timedelta

# Database configuration
DATABASE_URL = "postgresql://postgres:password@localhost:5434/ecommerce_perf"

fake = Faker()

def populate_database():
    """Populate database with test data"""
    
    engine = create_engine(DATABASE_URL)
    
    print("🔄 Populating database with test data...")
    
    # Check if data already exists first
    with engine.connect() as check_conn:
        result = check_conn.execute(text("SELECT COUNT(*) FROM products")).scalar()
        if result > 0:
            print(f"⚠️  Database already has {result} products. Skipping population.")
            return
    
    # Now populate with transaction
    with engine.begin() as conn:
        print("📦 Creating products...")
        # Insert products (2000 products - enough to show performance issues)
        brands = ['Apple', 'Samsung', 'Nike', 'Adidas', 'Sony', 'Canon', 'Dell', 'HP', 'Lenovo', 'Microsoft']
        categories = list(range(1, 20))  # We have 19 categories
        
        for i in range(1, 2001):
            product_name = fake.catch_phrase()
            brand = random.choice(brands)
            category_id = random.choice(categories)
            price = round(random.uniform(10.99, 2999.99), 2)
            rating = round(random.uniform(1.0, 5.0), 2)
            
            conn.execute(text("""
                INSERT INTO products (name, description, price, category_id, brand, sku, stock_quantity, rating, is_active)
                VALUES (:name, :desc, :price, :cat_id, :brand, :sku, :stock, :rating, true)
            """), {
                "name": product_name,
                "desc": fake.text(300),
                "price": price,
                "cat_id": category_id,
                "brand": brand,
                "sku": f"SKU-{i:06d}",
                "stock": random.randint(0, 1000),
                "rating": rating
            })
            
            if i % 500 == 0:
                print(f"   Created {i} products...")
    
    # Show summary after completion
    with engine.connect() as conn2:
        print("\n📊 Database Summary:")
        tables = ['products', 'users', 'orders', 'order_items', 'reviews', 'product_views']
        for table in tables:
            count = conn2.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
            print(f"   {table}: {count:,} records")

if __name__ == "__main__":
    populate_database()

-- Performance Optimization Database Indexes
-- These indexes dramatically improve query performance for the optimized endpoints

-- Products table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_brand ON products(brand);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_category_id ON products(category_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_price ON products(price);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_rating ON products(rating DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_is_active ON products(is_active);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_name_text ON products USING gin(to_tsvector('english', name));
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_description_text ON products USING gin(to_tsvector('english', description));

-- Composite indexes for common query patterns
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_active_brand ON products(is_active, brand) WHERE is_active = true;
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_active_category ON products(is_active, category_id) WHERE is_active = true;
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_products_active_price ON products(is_active, price) WHERE is_active = true;

-- Orders table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_id ON orders(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_created_at ON orders(created_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_status ON orders(status);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_status ON orders(user_id, status);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_orders_user_created ON orders(user_id, created_at DESC);

-- Order items table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_order_items_order_id ON order_items(order_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_order_items_product_id ON order_items(product_id);

-- Reviews table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_reviews_product_id ON reviews(product_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_reviews_user_id ON reviews(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_reviews_created_at ON reviews(created_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_reviews_product_created ON reviews(product_id, created_at DESC);

-- Product views table indexes (for analytics)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_product_views_product_id ON product_views(product_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_product_views_viewed_at ON product_views(viewed_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_product_views_product_date ON product_views(product_id, viewed_at DESC);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_product_views_referrer ON product_views(referrer);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_product_views_device ON product_views(device_type);

-- Categories table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_categories_name ON categories(name);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_categories_parent_id ON categories(parent_id);

-- Users table indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_created_at ON users(created_at DESC);

-- Cart and wishlist indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_cart_items_user_id ON cart_items(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_cart_items_product_id ON cart_items(product_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wishlist_items_user_id ON wishlist_items(user_id);
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_wishlist_items_product_id ON wishlist_items(product_id);

-- Optimize PostgreSQL for better performance
-- Update table statistics for query planner
ANALYZE products;
ANALYZE orders;
ANALYZE order_items;
ANALYZE reviews;
ANALYZE product_views;
ANALYZE categories;
ANALYZE users;

-- Enable query plan caching
-- These settings improve repeated query performance
-- Note: These would typically go in postgresql.conf in production

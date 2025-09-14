-- E-Commerce Performance Test Database
-- This script creates a large dataset for performance optimization testing

-- Enable extensions for better performance testing
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Categories table
CREATE TABLE categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    parent_id INTEGER REFERENCES categories(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table (intentionally missing critical indexes)
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    price DECIMAL(12, 2) NOT NULL,
    category_id INTEGER REFERENCES categories(id),
    brand VARCHAR(100),
    sku VARCHAR(50) UNIQUE,
    stock_quantity INTEGER DEFAULT 0,
    weight DECIMAL(8, 2),
    dimensions JSONB,
    rating DECIMAL(3, 2) DEFAULT 0.0,
    review_count INTEGER DEFAULT 0,
    tags TEXT[],
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    phone VARCHAR(20),
    date_of_birth DATE,
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    zip_code VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- Orders table  
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    order_number VARCHAR(50) UNIQUE NOT NULL,
    total_amount DECIMAL(12, 2) NOT NULL,
    tax_amount DECIMAL(10, 2) DEFAULT 0,
    shipping_amount DECIMAL(10, 2) DEFAULT 0,
    discount_amount DECIMAL(10, 2) DEFAULT 0,
    status VARCHAR(50) DEFAULT 'pending',
    payment_method VARCHAR(50),
    shipping_address JSONB,
    billing_address JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    shipped_at TIMESTAMP,
    delivered_at TIMESTAMP,
    cancelled_at TIMESTAMP
);

-- Order items table
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER REFERENCES orders(id),
    product_id INTEGER REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_price DECIMAL(12, 2) NOT NULL,
    discount_amount DECIMAL(10, 2) DEFAULT 0
);

-- Reviews table
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    user_id INTEGER REFERENCES users(id),
    order_id INTEGER REFERENCES orders(id),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    title VARCHAR(200),
    comment TEXT,
    verified_purchase BOOLEAN DEFAULT false,
    helpful_votes INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Product views/impressions table (for analytics)
CREATE TABLE product_views (
    id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES products(id),
    user_id INTEGER REFERENCES users(id),
    session_id VARCHAR(100),
    ip_address INET,
    user_agent TEXT,
    referrer VARCHAR(500),
    page_url VARCHAR(500),
    viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    view_duration INTEGER, -- seconds
    device_type VARCHAR(50),
    browser VARCHAR(50)
);

-- Cart items table (for abandoned cart analysis)
CREATE TABLE cart_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product_id INTEGER REFERENCES products(id),
    session_id VARCHAR(100),
    quantity INTEGER NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Wishlist items table
CREATE TABLE wishlist_items (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    product_id INTEGER REFERENCES products(id),
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, product_id)
);

-- Insert sample categories
INSERT INTO categories (name, description, parent_id) VALUES 
('Electronics', 'Electronic devices and gadgets', NULL),
('Computers', 'Laptops, desktops, and accessories', 1),
('Mobile Phones', 'Smartphones and accessories', 1),
('Audio', 'Headphones, speakers, and audio equipment', 1),
('Clothing', 'Fashion and apparel', NULL),
('Men''s Clothing', 'Clothing for men', 5),
('Women''s Clothing', 'Clothing for women', 5),
('Children''s Clothing', 'Clothing for children', 5),
('Books', 'Books and literature', NULL),
('Fiction', 'Fiction books', 9),
('Non-Fiction', 'Non-fiction books', 9),
('Home & Garden', 'Home improvement and gardening', NULL),
('Furniture', 'Home and office furniture', 12),
('Kitchen', 'Kitchen appliances and tools', 12),
('Sports', 'Sports equipment and accessories', NULL),
('Fitness', 'Fitness equipment and accessories', 15),
('Outdoor', 'Outdoor sports and activities', 15),
('Beauty', 'Beauty and personal care', NULL),
('Automotive', 'Car parts and accessories', NULL);

-- Generate large dataset for performance testing
DO $$
DECLARE
    i INTEGER;
    j INTEGER;
    k INTEGER;
    user_count INTEGER := 50000;  -- 50K users
    product_count INTEGER := 100000;  -- 100K products
    order_count INTEGER := 500000;  -- 500K orders  
    review_count INTEGER := 1000000;  -- 1M reviews
    view_count INTEGER := 5000000;  -- 5M product views
    brands CONSTANT TEXT[] := ARRAY['Apple', 'Samsung', 'Nike', 'Adidas', 'Sony', 'Canon', 'Dell', 'HP', 'Lenovo', 'Microsoft', 'Google', 'Amazon', 'Netflix', 'Disney', 'IKEA', 'H&M', 'Zara', 'Uniqlo', 'Walmart', 'Target'];
    statuses CONSTANT TEXT[] := ARRAY['pending', 'processing', 'shipped', 'delivered', 'cancelled', 'returned'];
    device_types CONSTANT TEXT[] := ARRAY['desktop', 'mobile', 'tablet', 'smart-tv'];
    browsers CONSTANT TEXT[] := ARRAY['Chrome', 'Safari', 'Firefox', 'Edge', 'Opera'];
BEGIN
    RAISE NOTICE 'Starting data generation...';

    -- Insert users
    RAISE NOTICE 'Generating % users...', user_count;
    FOR i IN 1..user_count LOOP
        INSERT INTO users (email, first_name, last_name, phone, city, state, country, zip_code, date_of_birth, created_at, last_login) VALUES 
        (
            'user' || i || '@example.com',
            'FirstName' || i,
            'LastName' || i,
            '+1' || LPAD((1000000000 + i)::TEXT, 10, '0'),
            'City' || (i % 1000),
            'State' || (i % 50),
            CASE (i % 10) 
                WHEN 0 THEN 'USA'
                WHEN 1 THEN 'UK'
                WHEN 2 THEN 'Canada' 
                WHEN 3 THEN 'Germany'
                WHEN 4 THEN 'France'
                WHEN 5 THEN 'Japan'
                WHEN 6 THEN 'Australia'
                WHEN 7 THEN 'Brazil'
                WHEN 8 THEN 'India'
                ELSE 'China'
            END,
            LPAD((i % 99999)::TEXT, 5, '0'),
            CURRENT_DATE - INTERVAL '1 day' * FLOOR(RANDOM() * 365 * 30), -- Random birthdate in last 30 years
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 365), -- Random created date
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 30) -- Random login in last 30 days
        );
        
        -- Progress indicator
        IF i % 10000 = 0 THEN
            RAISE NOTICE 'Generated % users', i;
        END IF;
    END LOOP;

    -- Insert products with realistic data
    RAISE NOTICE 'Generating % products...', product_count;
    FOR i IN 1..product_count LOOP
        INSERT INTO products (name, description, price, category_id, brand, sku, stock_quantity, weight, dimensions, rating, review_count, tags, created_at) VALUES 
        (
            brands[((i % 20) + 1)] || ' Product ' || i,
            'This is a detailed description for product ' || i || '. It includes multiple keywords for search optimization and performance testing. The product features advanced technology, premium materials, and excellent craftsmanship. Perfect for daily use and professional applications.',
            ROUND((RANDOM() * 2000 + 10)::NUMERIC, 2),
            ((i % 19) + 1),  -- Random category
            brands[((i % 20) + 1)],
            'SKU-' || LPAD(i::TEXT, 8, '0'),
            FLOOR(RANDOM() * 1000)::INTEGER,
            ROUND((RANDOM() * 10 + 0.1)::NUMERIC, 2),
            jsonb_build_object(
                'length', ROUND((RANDOM() * 50 + 1)::NUMERIC, 2),
                'width', ROUND((RANDOM() * 50 + 1)::NUMERIC, 2),
                'height', ROUND((RANDOM() * 50 + 1)::NUMERIC, 2)
            ),
            ROUND((RANDOM() * 4 + 1)::NUMERIC, 2),
            FLOOR(RANDOM() * 500)::INTEGER,
            ARRAY[
                'tag' || (i % 50), 
                'category' || ((i % 19) + 1), 
                'brand' || ((i % 20) + 1),
                CASE WHEN i % 3 = 0 THEN 'bestseller' ELSE 'regular' END,
                CASE WHEN i % 5 = 0 THEN 'on-sale' ELSE 'full-price' END
            ],
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 365 * 2)
        );
        
        -- Progress indicator
        IF i % 20000 = 0 THEN
            RAISE NOTICE 'Generated % products', i;
        END IF;
    END LOOP;

    -- Insert orders with items
    RAISE NOTICE 'Generating % orders...', order_count;
    FOR i IN 1..order_count LOOP
        INSERT INTO orders (user_id, order_number, total_amount, tax_amount, shipping_amount, status, payment_method, shipping_address, billing_address, created_at, shipped_at, delivered_at) VALUES 
        (
            ((i % user_count) + 1),
            'ORD-' || LPAD(i::TEXT, 10, '0'),
            ROUND((RANDOM() * 1000 + 20)::NUMERIC, 2),
            ROUND((RANDOM() * 100 + 5)::NUMERIC, 2),
            ROUND((RANDOM() * 50 + 5)::NUMERIC, 2),
            statuses[((i % 6) + 1)],
            CASE (i % 4)
                WHEN 0 THEN 'credit_card'
                WHEN 1 THEN 'debit_card'
                WHEN 2 THEN 'paypal'
                ELSE 'bank_transfer'
            END,
            jsonb_build_object(
                'street', (i % 9999) || ' Main St',
                'city', 'City' || (i % 100),
                'state', 'State' || (i % 50),
                'zip', LPAD((i % 99999)::TEXT, 5, '0'),
                'country', 'USA'
            ),
            jsonb_build_object(
                'street', (i % 9999) || ' Billing Ave',
                'city', 'City' || (i % 100),  
                'state', 'State' || (i % 50),
                'zip', LPAD((i % 99999)::TEXT, 5, '0'),
                'country', 'USA'
            ),
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 365),
            CASE WHEN i % 6 IN (2,3,4) THEN CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 30) ELSE NULL END,
            CASE WHEN i % 6 = 3 THEN CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 20) ELSE NULL END
        );
        
        -- Add 1-5 items per order
        FOR j IN 1..(FLOOR(RANDOM() * 5) + 1) LOOP
            INSERT INTO order_items (order_id, product_id, quantity, unit_price, total_price) 
            SELECT 
                i,
                ((FLOOR(RANDOM() * product_count) + 1)::INTEGER),
                (FLOOR(RANDOM() * 3) + 1)::INTEGER,
                p.price,
                p.price * (FLOOR(RANDOM() * 3) + 1)
            FROM products p 
            WHERE p.id = ((FLOOR(RANDOM() * product_count) + 1)::INTEGER)
            LIMIT 1;
        END LOOP;
        
        -- Progress indicator
        IF i % 50000 = 0 THEN
            RAISE NOTICE 'Generated % orders', i;
        END IF;
    END LOOP;

    -- Insert reviews
    RAISE NOTICE 'Generating % reviews...', review_count;
    FOR i IN 1..review_count LOOP
        INSERT INTO reviews (product_id, user_id, order_id, rating, title, comment, verified_purchase, helpful_votes, created_at) VALUES 
        (
            ((i % product_count) + 1),
            ((i % user_count) + 1),
            CASE WHEN i % 3 = 0 THEN ((i % order_count) + 1) ELSE NULL END,
            FLOOR(RANDOM() * 5) + 1,
            'Review title ' || i,
            'This is review comment ' || i || '. The product exceeded my expectations with excellent quality and fast delivery. Highly recommended for anyone looking for reliable and affordable options. Great customer service and value for money.',
            i % 3 = 0,
            FLOOR(RANDOM() * 50)::INTEGER,
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 365)
        );
        
        -- Progress indicator
        IF i % 100000 = 0 THEN
            RAISE NOTICE 'Generated % reviews', i;
        END IF;
    END LOOP;

    -- Insert product views for analytics
    RAISE NOTICE 'Generating % product views...', view_count;
    FOR i IN 1..view_count LOOP
        INSERT INTO product_views (product_id, user_id, session_id, ip_address, user_agent, referrer, page_url, viewed_at, view_duration, device_type, browser) VALUES 
        (
            ((i % product_count) + 1),
            CASE WHEN i % 4 = 0 THEN ((i % user_count) + 1) ELSE NULL END, -- 25% logged in users
            'session_' || (i % 1000000),
            ('192.168.' || (i % 255) || '.' || (i % 255))::INET,
            browsers[((i % 5) + 1)] || ' ' || (RANDOM() * 100 + 50)::INTEGER || '.0',
            CASE (i % 8)
                WHEN 0 THEN 'https://google.com/search'
                WHEN 1 THEN 'https://facebook.com'
                WHEN 2 THEN 'https://amazon.com'
                WHEN 3 THEN 'direct'
                WHEN 4 THEN 'https://twitter.com'
                WHEN 5 THEN 'https://instagram.com'
                WHEN 6 THEN 'https://youtube.com'
                ELSE 'https://other-site.com'
            END,
            '/products/' || ((i % product_count) + 1),
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 90), -- Last 90 days
            FLOOR(RANDOM() * 300 + 10)::INTEGER, -- 10-310 seconds
            device_types[((i % 4) + 1)],
            browsers[((i % 5) + 1)]
        );
        
        -- Progress indicator  
        IF i % 500000 = 0 THEN
            RAISE NOTICE 'Generated % product views', i;
        END IF;
    END LOOP;

    -- Insert some cart and wishlist data
    RAISE NOTICE 'Generating cart and wishlist data...';
    FOR i IN 1..100000 LOOP
        -- Cart items
        INSERT INTO cart_items (user_id, product_id, session_id, quantity, added_at) VALUES 
        (
            ((i % user_count) + 1),
            ((i % product_count) + 1),
            'session_' || (i % 50000),
            FLOOR(RANDOM() * 5) + 1,
            CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 30)
        ) ON CONFLICT DO NOTHING;
        
        -- Wishlist items  
        IF i % 5 = 0 THEN
            INSERT INTO wishlist_items (user_id, product_id, added_at) VALUES 
            (
                ((i % user_count) + 1),
                ((i % product_count) + 1),
                CURRENT_TIMESTAMP - INTERVAL '1 day' * FLOOR(RANDOM() * 60)
            ) ON CONFLICT DO NOTHING;
        END IF;
    END LOOP;

END $$;

-- Update product ratings based on reviews (slow operation to optimize later)
UPDATE products SET 
    rating = COALESCE(review_stats.avg_rating, 0),
    review_count = COALESCE(review_stats.count, 0)
FROM (
    SELECT 
        product_id,
        AVG(rating::DECIMAL) as avg_rating,
        COUNT(*) as count
    FROM reviews 
    GROUP BY product_id
) review_stats
WHERE products.id = review_stats.product_id;

-- Create some slow materialized views for optimization later
CREATE MATERIALIZED VIEW slow_product_analytics AS
SELECT 
    p.id,
    p.name,
    p.brand,
    p.category_id,
    c.name as category_name,
    p.price,
    p.rating,
    p.review_count,
    COUNT(DISTINCT pv.id) as total_views,
    COUNT(DISTINCT pv.id) FILTER (WHERE pv.viewed_at > CURRENT_DATE - INTERVAL '30 days') as views_last_30_days,
    COUNT(DISTINCT oi.id) as total_orders,
    COUNT(DISTINCT oi.id) FILTER (WHERE oi.order_id IN (SELECT id FROM orders WHERE created_at > CURRENT_DATE - INTERVAL '30 days')) as orders_last_30_days,
    COALESCE(SUM(oi.total_price), 0) as total_revenue
FROM products p
LEFT JOIN categories c ON p.category_id = c.id
LEFT JOIN product_views pv ON p.id = pv.product_id
LEFT JOIN order_items oi ON p.id = oi.product_id
GROUP BY p.id, p.name, p.brand, p.category_id, c.name, p.price, p.rating, p.review_count;

-- Analyze tables for better query planning
ANALYZE;

RAISE NOTICE 'Database initialization completed successfully!';
RAISE NOTICE 'Data summary:';
RAISE NOTICE '- Users: %', (SELECT COUNT(*) FROM users);
RAISE NOTICE '- Products: %', (SELECT COUNT(*) FROM products);  
RAISE NOTICE '- Orders: %', (SELECT COUNT(*) FROM orders);
RAISE NOTICE '- Reviews: %', (SELECT COUNT(*) FROM reviews);
RAISE NOTICE '- Product Views: %', (SELECT COUNT(*) FROM product_views);

-- Create separate databases for each microservice
CREATE DATABASE user_service;
CREATE DATABASE product_service;
CREATE DATABASE order_service;

-- Grant permissions to the ecommerce_user
GRANT ALL PRIVILEGES ON DATABASE user_service TO ecommerce_user;
GRANT ALL PRIVILEGES ON DATABASE product_service TO ecommerce_user;
GRANT ALL PRIVILEGES ON DATABASE order_service TO ecommerce_user;

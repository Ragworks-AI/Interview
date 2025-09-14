#!/bin/bash

# Wait for database to be ready
echo "🔄 Waiting for database to be ready..."

until pg_isready -h postgres -U ecommerce_user -d ecommerce; do
  echo "⏳ Waiting for database connection..."
  sleep 2
done

echo "✅ Database is ready!"

# Create databases if they don't exist
echo "🔄 Creating service databases..."

PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -tc "SELECT 1 FROM pg_database WHERE datname = 'user_service'" | grep -q 1 || PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -c "CREATE DATABASE user_service;"

PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -tc "SELECT 1 FROM pg_database WHERE datname = 'product_service'" | grep -q 1 || PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -c "CREATE DATABASE product_service;"

PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -tc "SELECT 1 FROM pg_database WHERE datname = 'order_service'" | grep -q 1 || PGPASSWORD=ecommerce_password psql -h postgres -U ecommerce_user -d ecommerce -c "CREATE DATABASE order_service;"

echo "✅ All service databases ready!"

# Start the application
exec "$@"

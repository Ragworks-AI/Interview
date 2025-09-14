-- Create test database
CREATE DATABASE task_management_test;

-- Grant permissions to postgres user
GRANT ALL PRIVILEGES ON DATABASE task_management TO postgres;
GRANT ALL PRIVILEGES ON DATABASE task_management_test TO postgres;

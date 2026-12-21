--This SQL script creates a table named 'users' with the following columns:
-- Only if you want to recreate the table fresh:
--TRUNCATE TABLE customers;

-- ALTER TABLE users RENAME TO customers;

-- ALTER TABLE customers
-- ADD COLUMN IF NOT EXISTS user_role VARCHAR(20) NOT NULL DEFAULT 'CUSTOMER';

-- ALTER TABLE users
-- ADD COLUMN IF NOT EXISTS user_role VARCHAR(20) NOT NULL DEFAULT 'CUSTOMER'
-- CHECK (user_role IN ('CUSTOMER', 'ADMIN', 'STAFF', 'DRIVER', 'RESTAURANT_OWNER'));

-- DROP TABLE IF EXISTS users;

-- CREATE TABLE users (
--     id VARCHAR(36) PRIMARY KEY DEFAULT gen_random_uuid()::text,
--     password_hash VARCHAR(255) NOT NULL,
--     user_name VARCHAR(100) NOT NULL,
--     phone_number VARCHAR(20) NOT NULL UNIQUE,
--     email VARCHAR(150) NOT NULL UNIQUE,
--     landmark VARCHAR(255) NOT NULL,
--     latitude DOUBLE PRECISION NOT NULL,
--     longitude DOUBLE PRECISION NOT NULL,
--     pin_code VARCHAR(10) NOT NULL,
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );
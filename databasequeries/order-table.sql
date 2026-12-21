--ALTER TABLE orders ADD COLUMN user_id VARCHAR(36);  

-- CREATE TABLE orders (
--     order_id VARCHAR(36) PRIMARY KEY,
--     status VARCHAR(20) NOT NULL DEFAULT 'RECEIVED',
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );

-- CREATE TABLE order_items (
--     id SERIAL PRIMARY KEY,
--     order_id VARCHAR(36) REFERENCES orders(order_id),
--     item_name VARCHAR(100) NOT NULL,
--     quantity INT NOT NULL
-- );
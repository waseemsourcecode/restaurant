SELECT * FROM menu_items;
--ALTER TABLE menu_items ADD COLUMN quantity INT DEFAULT 0; 

-- UPDATE menu_items
-- SET quantity = 10;

-- #CREATE DATABASE restaurant_db;
CREATE TABLE menu_items (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL, 
    price DECIMAL(10, 2) NOT NULL,
    quantity INT DEFAULT 0, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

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

-- INSERT INTO menu_items (name, price) VALUES
--     ('Margherita Pizza', 8.99),
--     ('Pepperoni Pizza', 9.99),
--     ('Veggie Pizza', 10.99);


--SELECT * FROM menu_items;
--ALTER TABLE menu_items ADD COLUMN quantity INT DEFAULT 0; 
ALTER TABLE menu_items
ADD COLUMN IF NOT EXISTS is_available BOOLEAN NOT NULL DEFAULT TRUE;

-- Optional: remove quantity once your code no longer references it
-- ALTER TABLE menu_items DROP COLUMN IF EXISTS quantity;
-- UPDATE menu_items
-- SET quantity = 10;

-- #CREATE DATABASE restaurant_db;
-- CREATE TABLE menu_items (
--     id SERIAL PRIMARY KEY,
--     name VARCHAR(100) NOT NULL, 
--     price DECIMAL(10, 2) NOT NULL,
--     quantity INT DEFAULT 0, 
--     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
-- );



-- INSERT INTO menu_items (name, price) VALUES
--     ('Margherita Pizza', 8.99),
--     ('Pepperoni Pizza', 9.99),
--     ('Veggie Pizza', 10.99);


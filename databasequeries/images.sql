CREATE TABLE IF NOT EXISTS menu_images (
    id VARCHAR(16) PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(100) NOT NULL,
    image_data TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add image_url column to menu_items if it doesn't exist yet
ALTER TABLE menu_items
ADD COLUMN IF NOT EXISTS image_url TEXT;
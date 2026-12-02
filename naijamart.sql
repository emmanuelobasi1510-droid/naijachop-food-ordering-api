-- NaijaMart inventory management for MySQL 8.0.16 or later.
-- Prices are in Nigerian naira (NGN).

-- 1. Create and select the database.
CREATE DATABASE IF NOT EXISTS naijamart_db CHARACTER SET utf8mb4;
USE naijamart_db;

-- 2. Create the products table and inspect its structure.
CREATE TABLE IF NOT EXISTS products (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    description TEXT NOT NULL,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    quantity INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    CONSTRAINT uq_products_name UNIQUE (name),
    CONSTRAINT chk_products_price CHECK (price >= 0),
    CONSTRAINT chk_products_quantity CHECK (quantity >= 0)
) ENGINE = InnoDB;

SELECT DATABASE() AS database_name;
SHOW TABLES;
DESCRIBE products;

-- 3. Insert sample products. Keep existing values when an inserted name already exists.
INSERT INTO products (name, description, category, price, quantity) VALUES
    ('Mama Gold Parboiled Rice 5 kg', 'Long-grain parboiled rice for jollof and fried rice.', 'Grains', 12500.00, 16),
    ('Indomie Chicken Noodles 70 g', 'Single pack of chicken-flavoured instant noodles.', 'Noodles', 450.00, 85),
    ('Milo Chocolate Drink 400 g', 'Tin of chocolate malt beverage powder.', 'Beverages', 6250.00, 18),
    ('Peak Full Cream Milk 400 g', 'Tin of full-cream powdered milk.', 'Beverages', 7800.00, 12),
    ('Power Oil Vegetable Oil 1 L', 'Bottle of refined vegetable cooking oil.', 'Cooking Oil', 3950.00, 21),
    ('Golden Penny Spaghetti 500 g', 'Pack of dry spaghetti made from wheat.', 'Pasta', 950.00, 42),
    ('Ariel Detergent 900 g', 'Laundry powder for hand and machine washing.', 'Household', 4200.00, 8),
    ('Dettol Antiseptic Liquid 250 mL', 'Bottled antiseptic liquid for household use.', 'Household', 5000.00, 10),
    ('Chivita Orange Juice 1 L', 'Carton of orange juice.', 'Beverages', 2600.00, 24),
    ('Gala Classic Sausage Roll', 'Individually wrapped sausage roll.', 'Snacks', 350.00, 65),
    ('Oraimo Power Bank 10000 mAh', 'Portable USB charger with a 10000 mAh battery.', 'Electronics', 23500.00, 6),
    ('Binatone Dry Iron', 'Electric dry iron with adjustable temperature.', 'Electronics', 18500.00, 4)
ON DUPLICATE KEY UPDATE name = products.name;

-- 4. Retrieve all products.
SELECT * FROM products ORDER BY id;

-- Retrieve product names, prices and quantities.
SELECT name, price, quantity FROM products ORDER BY id;

-- Retrieve products in the Beverages category.
SELECT * FROM products WHERE category = 'Beverages' ORDER BY id;

-- Retrieve products priced above NGN 5,000.
SELECT * FROM products WHERE price > 5000.00 ORDER BY id;

-- Retrieve products with fewer than 10 units in stock.
SELECT * FROM products WHERE quantity < 10 ORDER BY id;

-- 5. Sort products alphabetically by name.
SELECT * FROM products ORDER BY name ASC;

-- Sort products from most to least expensive.
SELECT * FROM products ORDER BY price DESC, name ASC;

-- Retrieve the five cheapest products.
SELECT * FROM products ORDER BY price ASC, name ASC LIMIT 5;

-- Retrieve the three products with the highest stock quantities.
SELECT * FROM products ORDER BY quantity DESC, name ASC LIMIT 3;

-- 6. Update the price of the rice and verify the new price.
UPDATE products SET price = 13250.00 WHERE name = 'Mama Gold Parboiled Rice 5 kg';
SELECT id, name, price FROM products WHERE name = 'Mama Gold Parboiled Rice 5 kg';

-- Update the stock of the noodles and verify the new quantity.
UPDATE products SET quantity = 110 WHERE name = 'Indomie Chicken Noodles 70 g';
SELECT id, name, quantity FROM products WHERE name = 'Indomie Chicken Noodles 70 g';

-- Move the powdered milk to Dairy and verify the new category.
UPDATE products SET category = 'Dairy' WHERE name = 'Peak Full Cream Milk 400 g';
SELECT id, name, category FROM products WHERE name = 'Peak Full Cream Milk 400 g';

-- 7. Look up the dry iron's ID, delete by that ID and show the remaining products.
SET @product_id_to_delete = (SELECT id FROM products WHERE name = 'Binatone Dry Iron');
SELECT id, name FROM products WHERE id = @product_id_to_delete;
DELETE FROM products WHERE id = @product_id_to_delete;
SELECT * FROM products ORDER BY id;

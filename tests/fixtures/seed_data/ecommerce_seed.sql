-- Ecommerce Test Seed Data
-- Deterministic data for golden file tests

-- Customers (5 records)
INSERT INTO customers (id, name, email, city, created_at) VALUES
(1, 'Alice Johnson', 'alice@example.com', 'New York', '2024-01-15 10:00:00'),
(2, 'Bob Smith', 'bob@example.com', 'Los Angeles', '2024-02-20 14:30:00'),
(3, 'Carol Williams', 'carol@example.com', 'New York', '2024-03-10 09:15:00'),
(4, 'David Brown', 'david@example.com', 'Chicago', '2024-04-05 16:45:00'),
(5, 'Eva Martinez', 'eva@example.com', 'Los Angeles', '2023-12-01 11:00:00');

-- Products (6 records)
INSERT INTO products (id, title, description, price, category, created_at) VALUES
(1, 'Laptop Pro', 'High-performance laptop', 1299.99, 'Electronics', '2024-01-01 00:00:00'),
(2, 'Wireless Mouse', 'Ergonomic wireless mouse', 49.99, 'Electronics', '2024-01-01 00:00:00'),
(3, 'Keyboard Deluxe', 'Mechanical keyboard', 129.99, 'Electronics', '2024-01-01 00:00:00'),
(4, 'Monitor 27"', '4K display monitor', 399.99, 'Electronics', '2024-01-01 00:00:00'),
(5, 'USB Hub', '7-port USB hub', 29.99, 'Accessories', '2024-01-01 00:00:00'),
(6, 'Laptop Stand', 'Adjustable aluminum stand', 79.99, 'Accessories', '2024-01-01 00:00:00');

-- Orders (4 records)
INSERT INTO orders (id, customer_id, order_date, total_amount, status, created_at) VALUES
(1, 1, '2024-02-01', 1349.98, 'completed', '2024-02-01 10:00:00'),
(2, 2, '2024-02-15', 529.98, 'completed', '2024-02-15 14:00:00'),
(3, 1, '2024-03-01', 79.99, 'completed', '2024-03-01 09:00:00'),
(4, 3, '2024-03-20', 1699.98, 'pending', '2024-03-20 16:00:00');

-- Order Items (7 records)
INSERT INTO order_items (id, order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 1, 1299.99),  -- Alice: Laptop Pro
(2, 1, 2, 1, 49.99),    -- Alice: Wireless Mouse
(3, 2, 3, 1, 129.99),   -- Bob: Keyboard Deluxe
(4, 2, 4, 1, 399.99),   -- Bob: Monitor 27"
(5, 3, 6, 1, 79.99),    -- Alice: Laptop Stand
(6, 4, 1, 1, 1299.99),  -- Carol: Laptop Pro
(7, 4, 4, 1, 399.99);   -- Carol: Monitor 27"

-- Reviews (5 records)
INSERT INTO reviews (id, customer_id, product_id, rating, comment, created_at) VALUES
(1, 1, 1, 5, 'Excellent laptop, very fast!', '2024-02-10 10:00:00'),
(2, 1, 2, 4, 'Good mouse, comfortable', '2024-02-10 10:05:00'),
(3, 2, 3, 5, 'Best keyboard I have used', '2024-02-20 15:00:00'),
(4, 2, 4, 4, 'Great display quality', '2024-02-20 15:05:00'),
(5, 3, 1, 5, 'Amazing performance', '2024-03-25 12:00:00');

-- Product Similarities (3 records)
INSERT INTO product_similarities (id, product_a_id, product_b_id, similarity_score) VALUES
(1, 1, 4, 0.85),  -- Laptop Pro ~ Monitor 27" (often bought together)
(2, 2, 3, 0.75),  -- Wireless Mouse ~ Keyboard Deluxe (input devices)
(3, 5, 6, 0.90);  -- USB Hub ~ Laptop Stand (accessories)

-- Reset sequences
SELECT setval('customers_id_seq', 5);
SELECT setval('products_id_seq', 6);
SELECT setval('orders_id_seq', 4);
SELECT setval('order_items_id_seq', 7);
SELECT setval('reviews_id_seq', 5);
SELECT setval('product_similarities_id_seq', 3);

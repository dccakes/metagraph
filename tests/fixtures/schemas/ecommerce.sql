-- Ecommerce Test Schema
-- Used by golden file tests
-- Tables: customers, products, orders, order_items, reviews, product_similarities

-- Customers
CREATE TABLE customers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    city VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products
CREATE TABLE products (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    price DECIMAL(10, 2) NOT NULL,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders (Customer places Order)
CREATE TABLE orders (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    order_date DATE NOT NULL,
    total_amount DECIMAL(10, 2),
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Order Items (Order contains Product) - Junction table
CREATE TABLE order_items (
    id SERIAL PRIMARY KEY,
    order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL DEFAULT 1,
    unit_price DECIMAL(10, 2) NOT NULL,
    UNIQUE(order_id, product_id)
);

-- Reviews (Customer reviews Product)
CREATE TABLE reviews (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    rating INTEGER CHECK (rating >= 1 AND rating <= 5),
    comment TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(customer_id, product_id)
);

-- Product Similarities (Product similar to Product) - Self-referential
CREATE TABLE product_similarities (
    id SERIAL PRIMARY KEY,
    product_a_id INTEGER NOT NULL REFERENCES products(id),
    product_b_id INTEGER NOT NULL REFERENCES products(id),
    similarity_score DECIMAL(3, 2),
    CHECK (product_a_id < product_b_id),  -- Prevent duplicates
    UNIQUE(product_a_id, product_b_id)
);

-- Indexes for performance
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_order_items_order ON order_items(order_id);
CREATE INDEX idx_order_items_product ON order_items(product_id);
CREATE INDEX idx_reviews_customer ON reviews(customer_id);
CREATE INDEX idx_reviews_product ON reviews(product_id);
CREATE INDEX idx_similarities_a ON product_similarities(product_a_id);
CREATE INDEX idx_similarities_b ON product_similarities(product_b_id);

-- =============================================================================
-- Schema Mapping (for GraphFlow introspection)
-- =============================================================================
-- Node Types:
--   Customer -> customers
--   Product -> products
--   Order -> orders
--
-- Edge Types:
--   PLACED: Customer -> Order (via orders.customer_id)
--   CONTAINS: Order -> Product (via order_items junction)
--   REVIEWED: Customer -> Product (via reviews)
--   SIMILAR_TO: Product <-> Product (via product_similarities, undirected)

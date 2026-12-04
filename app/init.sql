CREATE TABLE IF NOT EXISTS products (
    id     SERIAL PRIMARY KEY,
    name   TEXT NOT NULL,
    price  NUMERIC(10,2) NOT NULL CHECK (price > 0),
    stock  INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0)
);
CREATE TABLE IF NOT EXISTS cart_items (
    user_name  TEXT NOT NULL,
    product_id INTEGER NOT NULL REFERENCES products(id),
    qty        INTEGER NOT NULL CHECK (qty > 0),
    PRIMARY KEY (user_name, product_id)
);
CREATE TABLE IF NOT EXISTS orders (
    id         SERIAL PRIMARY KEY,
    user_name  TEXT NOT NULL,
    total      NUMERIC(12,2) NOT NULL,
    status     TEXT NOT NULL DEFAULT 'new',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS order_items (
    order_id   INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    qty        INTEGER NOT NULL,
    price      NUMERIC(10,2) NOT NULL,
    PRIMARY KEY (order_id, product_id)
);
INSERT INTO products (name, price, stock)
SELECT * FROM (VALUES
    ('Ноутбук', 350000.00, 10),
    ('Тышқан', 5000.00, 50),
    ('Пернетақта', 12000.00, 30)
) AS v(name, price, stock)
WHERE NOT EXISTS (SELECT 1 FROM products);

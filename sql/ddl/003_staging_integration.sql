CREATE TABLE IF NOT EXISTS staging.customers (
    customer_id INTEGER PRIMARY KEY, first_name TEXT, last_name TEXT, email TEXT,
    phone TEXT, gender TEXT, date_of_birth DATE, city TEXT, state TEXT,
    country TEXT, postal_code TEXT, customer_segment TEXT, registration_date DATE,
    updated_at TIMESTAMPTZ, record_hash TEXT,
    batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.products (
    product_id INTEGER PRIMARY KEY, product_name TEXT, category_id INTEGER,
    subcategory_id INTEGER, brand TEXT, supplier_id INTEGER, unit_cost NUMERIC(18,2),
    selling_price NUMERIC(18,2), product_status TEXT, updated_at TIMESTAMPTZ,
    record_hash TEXT, batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.orders (
    order_id INTEGER PRIMARY KEY, customer_id INTEGER, store_id INTEGER,
    order_date TIMESTAMPTZ, order_status TEXT, payment_status TEXT,
    shipping_status TEXT, subtotal NUMERIC(18,2), discount_amount NUMERIC(18,2),
    tax_amount NUMERIC(18,2), shipping_amount NUMERIC(18,2),
    total_amount NUMERIC(18,2), updated_at TIMESTAMPTZ,
    batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.order_items (
    order_item_id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER,
    quantity INTEGER, unit_price NUMERIC(18,2), discount_amount NUMERIC(18,2),
    line_total NUMERIC(18,2), batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.payments (
    payment_id INTEGER PRIMARY KEY, order_id INTEGER, payment_method TEXT,
    payment_amount NUMERIC(18,2), payment_status TEXT, transaction_date TIMESTAMPTZ,
    batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.inventory (
    inventory_id INTEGER PRIMARY KEY, product_id INTEGER, warehouse_id INTEGER,
    available_quantity INTEGER, reserved_quantity INTEGER, damaged_quantity INTEGER,
    snapshot_date DATE, batch_id UUID, rejected_reason TEXT
);

CREATE TABLE IF NOT EXISTS staging.stores (LIKE raw.stores INCLUDING ALL);
CREATE TABLE IF NOT EXISTS staging.warehouses (LIKE raw.warehouses INCLUDING ALL);
CREATE TABLE IF NOT EXISTS staging.shipments (LIKE raw.shipments INCLUDING ALL);

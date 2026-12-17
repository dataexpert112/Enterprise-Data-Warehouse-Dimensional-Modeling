CREATE TABLE IF NOT EXISTS raw.customers (
    raw_id BIGSERIAL PRIMARY KEY,
    customer_id INTEGER,
    first_name TEXT,
    last_name TEXT,
    email TEXT,
    phone TEXT,
    gender TEXT,
    date_of_birth DATE,
    city TEXT,
    state TEXT,
    country TEXT,
    postal_code TEXT,
    customer_segment TEXT,
    registration_date DATE,
    updated_at TIMESTAMPTZ,
    batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_system TEXT NOT NULL DEFAULT 'customer_system'
);

CREATE TABLE IF NOT EXISTS raw.orders (
    raw_id BIGSERIAL PRIMARY KEY,
    order_id INTEGER,
    customer_id INTEGER,
    store_id INTEGER,
    order_date TIMESTAMPTZ,
    order_status TEXT,
    payment_status TEXT,
    shipping_status TEXT,
    subtotal NUMERIC(18,2),
    discount_amount NUMERIC(18,2),
    tax_amount NUMERIC(18,2),
    shipping_amount NUMERIC(18,2),
    total_amount NUMERIC(18,2),
    updated_at TIMESTAMPTZ,
    batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_system TEXT NOT NULL DEFAULT 'order_system'
);

CREATE TABLE IF NOT EXISTS raw.order_items (
    raw_id BIGSERIAL PRIMARY KEY,
    order_item_id INTEGER,
    order_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    unit_price NUMERIC(18,2),
    discount_amount NUMERIC(18,2),
    line_total NUMERIC(18,2),
    batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_system TEXT NOT NULL DEFAULT 'order_system'
);

CREATE TABLE IF NOT EXISTS raw.products (
    raw_id BIGSERIAL PRIMARY KEY,
    product_id INTEGER,
    product_name TEXT,
    category_id INTEGER,
    subcategory_id INTEGER,
    brand TEXT,
    supplier_id INTEGER,
    unit_cost NUMERIC(18,2),
    selling_price NUMERIC(18,2),
    product_status TEXT,
    updated_at TIMESTAMPTZ,
    batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    source_system TEXT NOT NULL DEFAULT 'product_system'
);

CREATE TABLE IF NOT EXISTS raw.categories (
    raw_id BIGSERIAL PRIMARY KEY, category_id INTEGER, category_name TEXT,
    department_name TEXT, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'product_system'
);

CREATE TABLE IF NOT EXISTS raw.payments (
    raw_id BIGSERIAL PRIMARY KEY, payment_id INTEGER, order_id INTEGER,
    payment_method TEXT, payment_amount NUMERIC(18,2), payment_status TEXT,
    transaction_date TIMESTAMPTZ, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'payment_system'
);

CREATE TABLE IF NOT EXISTS raw.inventory (
    raw_id BIGSERIAL PRIMARY KEY, inventory_id INTEGER, product_id INTEGER,
    warehouse_id INTEGER, available_quantity INTEGER, reserved_quantity INTEGER,
    damaged_quantity INTEGER, snapshot_date DATE, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'inventory_system'
);

CREATE TABLE IF NOT EXISTS raw.stores (
    raw_id BIGSERIAL PRIMARY KEY, store_id INTEGER, store_name TEXT, city TEXT,
    state TEXT, country TEXT, region TEXT, store_type TEXT, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'store_system'
);

CREATE TABLE IF NOT EXISTS raw.warehouses (
    raw_id BIGSERIAL PRIMARY KEY, warehouse_id INTEGER, warehouse_name TEXT,
    city TEXT, state TEXT, country TEXT, warehouse_type TEXT, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'warehouse_system'
);

CREATE TABLE IF NOT EXISTS raw.shipments (
    raw_id BIGSERIAL PRIMARY KEY, shipment_id INTEGER, order_id INTEGER,
    warehouse_id INTEGER, shipping_date DATE, delivery_date DATE,
    shipment_status TEXT, shipping_method TEXT, batch_id UUID NOT NULL DEFAULT gen_random_uuid(),
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT now(), source_system TEXT NOT NULL DEFAULT 'shipping_system'
);

CREATE TABLE IF NOT EXISTS dimensions.dim_customer (
    customer_key BIGSERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    customer_name TEXT NOT NULL,
    email TEXT,
    city TEXT,
    state TEXT,
    country TEXT,
    customer_segment TEXT,
    effective_start_date DATE NOT NULL,
    effective_end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    record_hash TEXT,
    UNIQUE (customer_id, effective_start_date)
);
CREATE INDEX IF NOT EXISTS idx_dim_customer_natural ON dimensions.dim_customer(customer_id, is_current);

CREATE TABLE IF NOT EXISTS dimensions.dim_product (
    product_key BIGSERIAL PRIMARY KEY,
    product_id INTEGER NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT,
    subcategory TEXT,
    brand TEXT,
    supplier_id INTEGER,
    effective_start_date DATE NOT NULL,
    effective_end_date DATE,
    is_current BOOLEAN NOT NULL DEFAULT TRUE,
    record_hash TEXT,
    UNIQUE (product_id, effective_start_date)
);

CREATE TABLE IF NOT EXISTS dimensions.dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    day INTEGER, day_name TEXT, week INTEGER, month INTEGER, month_name TEXT,
    quarter INTEGER, year INTEGER, fiscal_month INTEGER, fiscal_quarter INTEGER,
    fiscal_year INTEGER, is_weekend BOOLEAN, is_holiday BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS dimensions.dim_store (
    store_key BIGSERIAL PRIMARY KEY, store_id INTEGER UNIQUE NOT NULL,
    store_name TEXT, city TEXT, state TEXT, country TEXT, region TEXT, store_type TEXT
);
CREATE TABLE IF NOT EXISTS dimensions.dim_warehouse (
    warehouse_key BIGSERIAL PRIMARY KEY, warehouse_id INTEGER UNIQUE NOT NULL,
    warehouse_name TEXT, location TEXT, warehouse_type TEXT
);
CREATE TABLE IF NOT EXISTS dimensions.dim_payment_method (
    payment_method_key BIGSERIAL PRIMARY KEY, payment_method TEXT UNIQUE,
    payment_category TEXT
);
CREATE TABLE IF NOT EXISTS dimensions.dim_shipping_method (
    shipping_method_key BIGSERIAL PRIMARY KEY, shipping_method TEXT UNIQUE,
    shipping_category TEXT
);
CREATE TABLE IF NOT EXISTS dimensions.dim_order_status (
    order_status_key BIGSERIAL PRIMARY KEY, order_status TEXT UNIQUE,
    status_category TEXT
);
CREATE TABLE IF NOT EXISTS dimensions.dim_geography (
    geography_key BIGSERIAL PRIMARY KEY,
    city TEXT, state TEXT, country TEXT, region TEXT, continent TEXT,
    UNIQUE (city, state, country)
);

INSERT INTO dimensions.dim_customer(customer_id,customer_name,effective_start_date,is_current)
VALUES (-1,'Unknown Customer','1900-01-01',TRUE) ON CONFLICT DO NOTHING;
INSERT INTO dimensions.dim_product(product_id,product_name,effective_start_date,is_current)
VALUES (-1,'Unknown Product','1900-01-01',TRUE) ON CONFLICT DO NOTHING;
INSERT INTO dimensions.dim_store(store_id,store_name,city,state,country,region,store_type)
VALUES (-1,'Unknown Store','Unknown','Unknown','Unknown','Unknown','Unknown') ON CONFLICT DO NOTHING;
INSERT INTO dimensions.dim_warehouse(warehouse_id,warehouse_name,location,warehouse_type)
VALUES (-1,'Unknown Warehouse','Unknown','Unknown') ON CONFLICT DO NOTHING;

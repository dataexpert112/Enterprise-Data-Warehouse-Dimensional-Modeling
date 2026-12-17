CREATE TABLE IF NOT EXISTS facts.fact_sales (
    sales_key BIGSERIAL,
    order_id INTEGER NOT NULL,
    order_item_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    product_key BIGINT NOT NULL REFERENCES dimensions.dim_product(product_key),
    store_key BIGINT NOT NULL REFERENCES dimensions.dim_store(store_key),
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(18,2) NOT NULL,
    gross_sales_amount NUMERIC(18,2) NOT NULL,
    discount_amount NUMERIC(18,2) NOT NULL DEFAULT 0,
    net_sales_amount NUMERIC(18,2) NOT NULL,
    cost_amount NUMERIC(18,2) NOT NULL,
    profit_amount NUMERIC(18,2) NOT NULL,
    PRIMARY KEY (sales_key, date_key),
    UNIQUE (order_item_id)
) PARTITION BY RANGE (date_key);

CREATE TABLE IF NOT EXISTS facts.fact_sales_default PARTITION OF facts.fact_sales DEFAULT;

CREATE TABLE IF NOT EXISTS facts.fact_orders (
    order_key BIGSERIAL PRIMARY KEY,
    order_id INTEGER UNIQUE NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    store_key BIGINT NOT NULL REFERENCES dimensions.dim_store(store_key),
    order_status_key BIGINT NOT NULL REFERENCES dimensions.dim_order_status(order_status_key),
    total_items INTEGER,
    subtotal NUMERIC(18,2),
    discount_amount NUMERIC(18,2),
    tax_amount NUMERIC(18,2),
    shipping_amount NUMERIC(18,2),
    total_amount NUMERIC(18,2)
);

CREATE TABLE IF NOT EXISTS facts.fact_payments (
    payment_key BIGSERIAL PRIMARY KEY,
    payment_id INTEGER UNIQUE NOT NULL,
    order_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    payment_method_key BIGINT NOT NULL REFERENCES dimensions.dim_payment_method(payment_method_key),
    payment_amount NUMERIC(18,2) NOT NULL,
    payment_status TEXT
);

CREATE TABLE IF NOT EXISTS facts.fact_inventory_snapshot (
    inventory_key BIGSERIAL,
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    product_key BIGINT NOT NULL REFERENCES dimensions.dim_product(product_key),
    warehouse_key BIGINT NOT NULL REFERENCES dimensions.dim_warehouse(warehouse_key),
    available_quantity INTEGER,
    reserved_quantity INTEGER,
    damaged_quantity INTEGER,
    total_quantity INTEGER,
    PRIMARY KEY (inventory_key, date_key),
    UNIQUE (date_key, product_key, warehouse_key)
) PARTITION BY RANGE (date_key);
CREATE TABLE IF NOT EXISTS facts.fact_inventory_snapshot_default
    PARTITION OF facts.fact_inventory_snapshot DEFAULT;

CREATE TABLE IF NOT EXISTS facts.fact_shipments (
    shipment_key BIGSERIAL PRIMARY KEY,
    shipment_id INTEGER UNIQUE NOT NULL,
    order_id INTEGER NOT NULL,
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    warehouse_key BIGINT NOT NULL REFERENCES dimensions.dim_warehouse(warehouse_key),
    shipping_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    delivery_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    shipping_method_key BIGINT REFERENCES dimensions.dim_shipping_method(shipping_method_key),
    delivery_duration_days INTEGER
);

CREATE TABLE IF NOT EXISTS facts.fact_customer_activity (
    activity_key BIGSERIAL PRIMARY KEY,
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    activity_type TEXT NOT NULL,
    order_id INTEGER,
    activity_count INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS facts.fact_order_fulfillment_accumulating (
    order_id INTEGER PRIMARY KEY,
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    order_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    payment_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    processing_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    shipping_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    delivery_date_key INTEGER REFERENCES dimensions.dim_date(date_key),
    total_amount NUMERIC(18,2),
    fulfillment_status TEXT
);

CREATE TABLE IF NOT EXISTS facts.fact_customer_promotion_participation (
    campaign_key BIGINT NOT NULL,
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    date_key INTEGER NOT NULL REFERENCES dimensions.dim_date(date_key),
    participation_count INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (campaign_key, customer_key, date_key)
);

CREATE INDEX IF NOT EXISTS idx_fact_sales_customer ON facts.fact_sales(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_sales_product ON facts.fact_sales(product_key);
CREATE INDEX IF NOT EXISTS idx_fact_orders_customer ON facts.fact_orders(customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_payments_order ON facts.fact_payments(order_id);

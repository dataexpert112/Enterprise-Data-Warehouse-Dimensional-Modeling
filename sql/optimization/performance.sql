-- Partition and index verification
SELECT parent.relname AS parent_table,
       child.relname AS partition_name
FROM pg_inherits
JOIN pg_class parent ON pg_inherits.inhparent=parent.oid
JOIN pg_class child ON pg_inherits.inhrelid=child.oid
WHERE parent.relname IN ('fact_sales','fact_inventory_snapshot')
ORDER BY parent.relname,child.relname;

-- Foreign-key lookup and reporting indexes
CREATE INDEX IF NOT EXISTS idx_fact_sales_date_customer
ON facts.fact_sales(date_key,customer_key);
CREATE INDEX IF NOT EXISTS idx_fact_inventory_product_date
ON facts.fact_inventory_snapshot(product_key,date_key);
CREATE INDEX IF NOT EXISTS idx_fact_shipments_status_date
ON facts.fact_shipments(delivery_date_key,shipping_method_key);

-- Representative plan
EXPLAIN (ANALYZE, BUFFERS)
SELECT d.full_date,SUM(s.net_sales_amount)
FROM facts.fact_sales s
JOIN dimensions.dim_date d ON d.date_key=s.date_key
WHERE d.full_date >= DATE '2026-01-01'
GROUP BY d.full_date
ORDER BY d.full_date;

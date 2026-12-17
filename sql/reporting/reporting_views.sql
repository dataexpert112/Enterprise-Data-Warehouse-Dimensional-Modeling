CREATE OR REPLACE VIEW reporting.executive_sales_overview AS
SELECT d.full_date,
       SUM(s.gross_sales_amount) AS gross_revenue,
       SUM(s.net_sales_amount) AS net_revenue,
       SUM(s.profit_amount) AS gross_profit,
       CASE WHEN SUM(s.net_sales_amount)=0 THEN 0
            ELSE ROUND(100.0*SUM(s.profit_amount)/SUM(s.net_sales_amount),2) END AS gross_margin_pct,
       SUM(s.quantity) AS units_sold
FROM facts.fact_sales s
JOIN dimensions.dim_date d ON d.date_key=s.date_key
GROUP BY d.full_date;

CREATE OR REPLACE VIEW reporting.customer_segmentation AS
SELECT c.customer_key, c.customer_id, c.customer_name, c.customer_segment,
       COUNT(DISTINCT o.order_id) AS order_count,
       COALESCE(SUM(o.total_amount),0) AS customer_lifetime_value,
       CASE WHEN COUNT(DISTINCT o.order_id)>3 THEN 'Champion'
            WHEN COUNT(DISTINCT o.order_id)>1 THEN 'Repeat'
            ELSE 'New' END AS segment
FROM dimensions.dim_customer c
LEFT JOIN facts.fact_orders o ON o.customer_key=c.customer_key
WHERE c.is_current
GROUP BY c.customer_key,c.customer_id,c.customer_name,c.customer_segment;

CREATE OR REPLACE VIEW reporting.product_profitability AS
SELECT p.product_key,p.product_id,p.product_name,p.category,p.brand,
       SUM(s.quantity) AS units_sold,
       SUM(s.net_sales_amount) AS net_revenue,
       SUM(s.profit_amount) AS gross_profit
FROM dimensions.dim_product p
JOIN facts.fact_sales s ON s.product_key=p.product_key
WHERE p.is_current
GROUP BY p.product_key,p.product_id,p.product_name,p.category,p.brand;

CREATE OR REPLACE VIEW reporting.store_performance AS
SELECT st.store_key,st.store_id,st.store_name,st.region,
       COUNT(DISTINCT o.order_id) AS order_count,
       SUM(o.total_amount) AS net_revenue
FROM dimensions.dim_store st
JOIN facts.fact_orders o ON o.store_key=st.store_key
GROUP BY st.store_key,st.store_id,st.store_name,st.region;

CREATE OR REPLACE VIEW reporting.inventory_status AS
SELECT d.full_date,p.product_name,w.warehouse_name,
       i.available_quantity,i.reserved_quantity,i.damaged_quantity,i.total_quantity
FROM facts.fact_inventory_snapshot i
JOIN dimensions.dim_date d ON d.date_key=i.date_key
JOIN dimensions.dim_product p ON p.product_key=i.product_key
JOIN dimensions.dim_warehouse w ON w.warehouse_key=i.warehouse_key;

CREATE OR REPLACE VIEW reporting.order_fulfillment AS
SELECT o.order_id,o.fulfillment_status,d.full_date AS order_date,
       pd.full_date AS payment_date,sd.full_date AS shipping_date,dd.full_date AS delivery_date,
       CASE WHEN dd.full_date IS NULL THEN NULL
            ELSE dd.full_date-d.full_date END AS fulfillment_days
FROM facts.fact_order_fulfillment_accumulating o
LEFT JOIN dimensions.dim_date d ON d.date_key=o.order_date_key
LEFT JOIN dimensions.dim_date pd ON pd.date_key=o.payment_date_key
LEFT JOIN dimensions.dim_date sd ON sd.date_key=o.shipping_date_key
LEFT JOIN dimensions.dim_date dd ON dd.date_key=o.delivery_date_key;


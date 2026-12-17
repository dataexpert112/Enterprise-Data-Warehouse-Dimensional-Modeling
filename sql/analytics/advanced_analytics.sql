-- Monthly revenue, running total, and month-over-month growth
WITH monthly AS (
    SELECT d.year,d.month,SUM(s.net_sales_amount) AS net_revenue
    FROM facts.fact_sales s JOIN dimensions.dim_date d ON d.date_key=s.date_key
    GROUP BY d.year,d.month
)
SELECT year,month,net_revenue,
       SUM(net_revenue) OVER (PARTITION BY year ORDER BY month) AS running_revenue,
       net_revenue-LAG(net_revenue) OVER (ORDER BY year,month) AS mom_change,
       CASE WHEN LAG(net_revenue) OVER (ORDER BY year,month)=0 THEN NULL
            ELSE ROUND(100.0*(net_revenue-LAG(net_revenue) OVER (ORDER BY year,month))
                 /LAG(net_revenue) OVER (ORDER BY year,month),2) END AS mom_growth_pct
FROM monthly ORDER BY year,month;

-- Customer lifetime value and purchase ranking
SELECT c.customer_id,c.customer_name,
       COUNT(DISTINCT o.order_id) AS order_count,
       SUM(o.total_amount) AS lifetime_value,
       DENSE_RANK() OVER (ORDER BY SUM(o.total_amount) DESC) AS value_rank
FROM dimensions.dim_customer c
JOIN facts.fact_orders o ON o.customer_key=c.customer_key
WHERE c.is_current
GROUP BY c.customer_id,c.customer_name
ORDER BY lifetime_value DESC;

-- Product contribution to category revenue
WITH product_sales AS (
    SELECT p.category,p.product_name,SUM(s.net_sales_amount) AS net_revenue
    FROM facts.fact_sales s JOIN dimensions.dim_product p ON p.product_key=s.product_key
    WHERE p.is_current GROUP BY p.category,p.product_name
)
SELECT *,net_revenue/SUM(net_revenue) OVER (PARTITION BY category) AS category_contribution
FROM product_sales ORDER BY category,net_revenue DESC;

-- Shipment fulfillment and duration
SELECT AVG(delivery_duration_days) AS avg_fulfillment_days,
       COUNT(*) FILTER (WHERE delivery_duration_days <= 5) * 100.0/NULLIF(COUNT(*),0) AS on_time_pct
FROM facts.fact_shipments;

-- Inventory turnover approximation
SELECT p.product_id,p.product_name,
       SUM(s.quantity) AS sold_units,
       AVG(i.available_quantity) AS average_available,
       CASE WHEN AVG(i.available_quantity)=0 THEN NULL
            ELSE SUM(s.quantity)/AVG(i.available_quantity) END AS turnover_ratio
FROM dimensions.dim_product p
JOIN facts.fact_sales s ON s.product_key=p.product_key
LEFT JOIN facts.fact_inventory_snapshot i ON i.product_key=p.product_key
WHERE p.is_current
GROUP BY p.product_id,p.product_name
ORDER BY turnover_ratio DESC NULLS LAST;

{{ config(materialized='table') }}
SELECT
    c.customer_key,
    c.customer_id,
    c.customer_segment,
    COUNT(DISTINCT o.order_id) AS order_count,
    SUM(o.total_amount) AS lifetime_value,
    AVG(o.total_amount) AS average_order_value
FROM dimensions.dim_customer c
LEFT JOIN {{ source('facts', 'fact_orders') }} o ON o.customer_key=c.customer_key
WHERE c.is_current
GROUP BY c.customer_key,c.customer_id,c.customer_segment

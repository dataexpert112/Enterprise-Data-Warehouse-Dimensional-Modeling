SELECT o.order_id
FROM {{ source('facts','fact_orders') }} o
WHERE NOT EXISTS (
    SELECT 1 FROM dimensions.dim_customer c
    WHERE c.customer_key=o.customer_key
)

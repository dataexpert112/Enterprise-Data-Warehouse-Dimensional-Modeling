{{ config(materialized='incremental', unique_key='order_id') }}
SELECT DISTINCT ON (order_id)
    order_id, customer_id, store_id, order_date, order_status,
    payment_status, shipping_status, subtotal, discount_amount,
    tax_amount, shipping_amount, total_amount, updated_at
FROM {{ source('raw', 'orders') }}
WHERE order_id IS NOT NULL
{% if is_incremental() %}
  AND updated_at > (SELECT COALESCE(MAX(updated_at), TIMESTAMPTZ '1900-01-01') FROM {{ this }})
{% endif %}
ORDER BY order_id, updated_at DESC NULLS LAST

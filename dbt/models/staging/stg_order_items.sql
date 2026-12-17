SELECT DISTINCT ON (order_item_id)
    order_item_id, order_id, product_id, quantity,
    unit_price, discount_amount, line_total
FROM {{ source('raw', 'order_items') }}
WHERE order_item_id IS NOT NULL AND quantity > 0
ORDER BY order_item_id

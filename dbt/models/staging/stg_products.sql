SELECT DISTINCT ON (product_id)
    product_id, product_name, category_id, subcategory_id,
    brand, supplier_id, unit_cost, selling_price,
    product_status, updated_at
FROM {{ source('raw', 'products') }}
WHERE product_id IS NOT NULL
ORDER BY product_id, updated_at DESC NULLS LAST

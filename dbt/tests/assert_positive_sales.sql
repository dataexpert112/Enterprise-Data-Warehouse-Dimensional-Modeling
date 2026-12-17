SELECT *
FROM {{ source('facts','fact_sales') }}
WHERE quantity <= 0
   OR net_sales_amount < 0

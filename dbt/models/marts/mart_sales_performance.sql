{{ config(materialized='table') }}
SELECT
    d.full_date,
    d.month_name,
    d.quarter,
    d.year,
    st.store_name,
    st.region,
    p.category,
    SUM(s.gross_sales_amount) AS gross_revenue,
    SUM(s.net_sales_amount) AS net_revenue,
    SUM(s.cost_amount) AS cost_amount,
    SUM(s.profit_amount) AS gross_profit
FROM {{ source('facts', 'fact_sales') }} s
JOIN dimensions.dim_date d ON d.date_key=s.date_key
JOIN dimensions.dim_store st ON st.store_key=s.store_key
JOIN dimensions.dim_product p ON p.product_key=s.product_key
GROUP BY d.full_date,d.month_name,d.quarter,d.year,st.store_name,st.region,p.category

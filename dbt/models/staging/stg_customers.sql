{{ config(materialized='table', unique_key='customer_id') }}
SELECT DISTINCT ON (customer_id)
    customer_id,
    btrim(first_name) AS first_name,
    btrim(last_name) AS last_name,
    lower(btrim(email)) AS email,
    city,
    state,
    country,
    customer_segment,
    registration_date,
    updated_at
FROM {{ source('raw', 'customers') }}
WHERE customer_id IS NOT NULL
ORDER BY customer_id, updated_at DESC NULLS LAST

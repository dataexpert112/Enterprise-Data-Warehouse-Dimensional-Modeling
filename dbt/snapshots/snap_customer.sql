{% snapshot snap_customer %}
{{
  config(
    target_schema='dimensions',
    unique_key='customer_id',
    strategy='check',
    check_cols=['customer_name','email','city','state','country','customer_segment'],
    invalidate_hard_deletes=True
  )
}}
SELECT
    customer_id,
    first_name || ' ' || last_name AS customer_name,
    email,
    city,
    state,
    country,
    customer_segment
FROM {{ source('raw','customers') }}
WHERE customer_id IS NOT NULL
{% endsnapshot %}

# Enterprise Data Warehouse & Dimensional Modeling Platform

A fully implemented, local PostgreSQL enterprise warehouse for a fictional multinational
retailer. It demonstrates source extraction, raw/staging layers, conformed dimensions,
SCD Type 1 and Type 2 history, transaction and snapshot facts, an accumulating order
lifecycle, factless promotion participation, dbt transformations, audit/reconciliation,
BI reporting, and a Streamlit dashboard.

## Architecture

```mermaid
flowchart LR
  A[CSV / JSON / API / PostgreSQL / Parquet] --> B[raw schema]
  B --> C[staging schema]
  C --> D[integration and business-key resolution]
  D --> E[dimensions schema]
  D --> F[facts schema]
  E --> G[analytics and reporting]
  F --> G
  G --> H[Streamlit / Power BI]
  I[audit and data quality] --> G
```

## Schema responsibilities

- `source`: source-system replica boundary.
- `raw`: immutable ingested records and ingestion metadata.
- `staging`: deduplicated, normalized, validated records.
- `integration`: keys and cross-system consolidation.
- `dimensions`: conformed analytical dimensions and SCD history.
- `facts`: transaction, periodic snapshot, accumulating snapshot, and factless facts.
- `analytics`: dbt marts and business calculations.
- `reporting`: BI-friendly PostgreSQL views.
- `audit`: loads, reconciliation, quality results, freshness, and quarantine.

## Fact grains

| Table | Grain |
|---|---|
| `facts.fact_sales` | one row per order line item |
| `facts.fact_orders` | one row per order |
| `facts.fact_payments` | one row per payment |
| `facts.fact_inventory_snapshot` | one row per product, warehouse, and snapshot date |
| `facts.fact_shipments` | one row per shipment |
| `facts.fact_customer_activity` | one customer activity event |
| `facts.fact_order_fulfillment_accumulating` | one current lifecycle row per order |
| `facts.fact_customer_promotion_participation` | customer participation in campaign on date |

The facts are additive over their stated grains. Do not aggregate sales and inventory
into the same query without joining through dimensions and preserving the separate grains.

## Star and snowflake model

The sales process is star-shaped: `fact_sales` connects directly to customer, product,
store, and date dimensions. Category and supplier attributes are stored in `dim_product`,
demonstrating a snowflake-style normalized product hierarchy when categories are split
out in source data and resolved during loading.

## SCD strategy

- Customer and product dimensions support SCD Type 2 through effective dates, current
  flags, and content hashes.
- Customer and product loading closes changed current rows and inserts a new version.
- Unknown customer/store/product/warehouse members protect fact loads from late or missing
  dimension records.
- The customer-campaign bridge demonstrates a many-to-many relationship.

## Quick start

1. Copy `.env.example` to `.env`.
2. Run `docker compose up -d --build postgres app`.
3. Generate data: `python src/generator/generate_source_data.py --customers 500 --orders 5000 --seed 42`.
4. Run the Python warehouse: `docker compose run --rm app`.
5. Open the dashboard: `docker compose up -d dashboard`, then visit
   `http://localhost:8501`.

PostgreSQL is available on port `5432`, database `enterprise_dw`, user `warehouse`,
and password `warehouse` by default.

## Commands

```bash
docker compose config
docker compose up -d --build
docker compose logs -f app
docker compose ps
docker compose down
docker compose down -v
python -m pytest -q
dbt compile --project-dir dbt --profiles-dir dbt
dbt run --project-dir dbt --profiles-dir dbt
dbt test --project-dir dbt --profiles-dir dbt
```

## Validation

The Python unit tests validate deterministic source generation and required DDL. Database
loading records pipeline, reconciliation, and quality results in `audit.*`. Stop dependent
publishing if reconciliation or quality status is `FAIL`.

## Power BI

Connect Power BI Desktop to PostgreSQL using the server host and warehouse credentials.
Import `reporting.executive_sales_overview`, `reporting.customer_segmentation`,
`reporting.product_profitability`, `reporting.store_performance`,
`reporting.inventory_status`, and `reporting.order_fulfillment`. Apply a refresh schedule
after the warehouse load completes.

## Performance

`fact_sales` and `fact_inventory_snapshot` use PostgreSQL range partitioning by date key.
Both retain a default partition for unmatched keys. Composite and foreign-key indexes
support customer, product, order, and payment access patterns.

## Host limitation

This execution environment did not expose Docker, PostgreSQL, or `python` on `PATH`, so
container and live database verification could not be run here. A project `.venv` was
created and the implementation, unit tests, SQL, dbt, and Docker configuration are ready
for the commands above.

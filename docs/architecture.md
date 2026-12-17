# Architecture and lineage

## Loading workflow

```mermaid
sequenceDiagram
  participant Source
  participant Raw
  participant Staging
  participant Dimensions
  participant Facts
  participant Reporting
  Source->>Raw: CSV extraction
  Raw->>Staging: Deduplicate and validate
  Staging->>Dimensions: Resolve and SCD history
  Staging->>Facts: Resolve surrogate keys
  Facts->>Reporting: BI-ready views
  Staging->>Audit: Reconciliation and quality
```

## Sales star schema

```mermaid
erDiagram
  FACT_SALES }o--|| DIM_DATE : date_key
  FACT_SALES }o--|| DIM_CUSTOMER : customer_key
  FACT_SALES }o--|| DIM_PRODUCT : product_key
  FACT_SALES }o--|| DIM_STORE : store_key
  DIM_PRODUCT }o--|| SOURCE_CATEGORY : category
```

## Metric definitions

- Gross Revenue: sum of `gross_sales_amount`.
- Net Revenue: sum of `net_sales_amount`.
- Gross Profit: sum of `profit_amount`.
- Gross Margin Percentage: gross profit divided by net revenue.
- Average Order Value: total order amount divided by distinct orders.
- Inventory Turnover: sold units divided by average available inventory.
- Fulfillment Rate: shipments delivered within five calendar days divided by shipped orders.

## Source-to-target lineage

| Source | Raw | Staging | Target |
|---|---|---|---|
| Customer CSV | `raw.customers` | `staging.customers` | `dimensions.dim_customer` |
| Product CSV | `raw.products` | `staging.products` | `dimensions.dim_product` |
| Order CSV | `raw.orders` | `staging.orders` | `facts.fact_orders` |
| Order item CSV | `raw.order_items` | `staging.order_items` | `facts.fact_sales` |
| Payment CSV | `raw.payments` | `staging.payments` | `facts.fact_payments` |
| Inventory CSV | `raw.inventory` | `staging.inventory` | `facts.fact_inventory_snapshot` |
| Shipment CSV | `raw.shipments` | `staging.shipments` | `facts.fact_shipments` |

import argparse
import os
import sys
import uuid
from pathlib import Path

import psycopg


PROJECT_ROOT = Path(__file__).resolve().parents[2]
TABLE_COLUMNS = {
    "customers": ["customer_id","first_name","last_name","email","phone","gender","date_of_birth","city","state","country","postal_code","customer_segment","registration_date","updated_at"],
    "orders": ["order_id","customer_id","store_id","order_date","order_status","payment_status","shipping_status","subtotal","discount_amount","tax_amount","shipping_amount","total_amount","updated_at"],
    "order_items": ["order_item_id","order_id","product_id","quantity","unit_price","discount_amount","line_total"],
    "products": ["product_id","product_name","category_id","subcategory_id","brand","supplier_id","unit_cost","selling_price","product_status","updated_at"],
    "categories": ["category_id","category_name","department_name"],
    "payments": ["payment_id","order_id","payment_method","payment_amount","payment_status","transaction_date"],
    "inventory": ["inventory_id","product_id","warehouse_id","available_quantity","reserved_quantity","damaged_quantity","snapshot_date"],
    "stores": ["store_id","store_name","city","state","country","region","store_type"],
    "warehouses": ["warehouse_id","warehouse_name","city","state","country","warehouse_type"],
    "shipments": ["shipment_id","order_id","warehouse_id","shipping_date","delivery_date","shipment_status","shipping_method"],
}


def connection():
    return psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "enterprise_dw"),
        user=os.getenv("POSTGRES_USER", "warehouse"),
        password=os.getenv("POSTGRES_PASSWORD", "warehouse"),
    )


def execute_file(cursor, path: Path):
    cursor.execute(path.read_text(encoding="utf-8"))


def initialize(cursor):
    ddl_dir = PROJECT_ROOT / "sql" / "ddl"
    for sql_file in sorted(ddl_dir.glob("*.sql")):
        execute_file(cursor, sql_file)


def load_raw(cursor, raw_dir: Path):
    run_id = str(uuid.uuid4())
    for table, columns in TABLE_COLUMNS.items():
        csv_path = raw_dir / f"{table}.csv"
        if not csv_path.exists():
            raise FileNotFoundError(csv_path)
        target = f"raw.{table}"
        cursor.execute(f"TRUNCATE TABLE {target}")
        column_sql = ", ".join(columns)
        with cursor.copy(f"COPY {target} ({column_sql}) FROM STDIN WITH (FORMAT CSV, HEADER TRUE)") as copy:
            with csv_path.open("r", encoding="utf-8", newline="") as handle:
                copy.write(handle.read())
        cursor.execute(f"SELECT COUNT(*) FROM {target}")
        count = cursor.fetchone()[0]
        cursor.execute(
            """INSERT INTO audit.pipeline_runs(run_id,source_system,source_table,target_table,load_type,
               started_at,ended_at,duration_ms,source_record_count,loaded_record_count,rejected_record_count,status)
               VALUES (%s,%s,%s,%s,'FULL',now(),now(),0,%s,%s,0,'SUCCESS')""",
            (run_id, f"{table}_system", table, target, count, count),
        )


def build_staging_and_dimensions(cursor):
    cursor.execute("""
        TRUNCATE staging.customers, staging.products, staging.orders, staging.order_items,
                 staging.payments, staging.inventory, staging.stores, staging.warehouses, staging.shipments;

        INSERT INTO staging.customers
        SELECT DISTINCT ON (customer_id) customer_id, first_name, last_name, email, phone, gender,
               date_of_birth, city, state, country, postal_code, customer_segment,
               registration_date, updated_at,
               md5(concat_ws('|',customer_id,first_name,last_name,email,city,state,country,customer_segment)),
               batch_id, CASE WHEN customer_id IS NULL THEN 'Missing customer_id' ELSE NULL END
        FROM raw.customers
        WHERE customer_id IS NOT NULL
        ORDER BY customer_id, updated_at DESC NULLS LAST;

        INSERT INTO staging.products
        SELECT DISTINCT ON (product_id) product_id, product_name, category_id, subcategory_id, brand,
               supplier_id, unit_cost, selling_price, product_status, updated_at,
               md5(concat_ws('|',product_id,product_name,category_id,subcategory_id,brand,supplier_id)),
               batch_id, CASE WHEN unit_cost < 0 OR selling_price < 0 THEN 'Invalid price' ELSE NULL END
        FROM raw.products WHERE product_id IS NOT NULL
        ORDER BY product_id, updated_at DESC NULLS LAST;

        INSERT INTO staging.orders
        SELECT DISTINCT ON (order_id) order_id, customer_id, store_id, order_date, order_status,
               payment_status, shipping_status, subtotal, discount_amount, tax_amount,
               shipping_amount, total_amount, updated_at, batch_id,
               CASE WHEN total_amount < 0 THEN 'Negative total' ELSE NULL END
        FROM raw.orders WHERE order_id IS NOT NULL
        ORDER BY order_id, updated_at DESC NULLS LAST;

        INSERT INTO staging.order_items
        SELECT DISTINCT ON (order_item_id) order_item_id, order_id, product_id, quantity,
               unit_price, discount_amount, line_total, batch_id,
               CASE WHEN quantity <= 0 THEN 'Invalid quantity' ELSE NULL END
        FROM raw.order_items WHERE order_item_id IS NOT NULL
        ORDER BY order_item_id;

        INSERT INTO staging.payments
        SELECT DISTINCT ON (payment_id) payment_id, order_id, payment_method, payment_amount,
               payment_status, transaction_date, batch_id,
               CASE WHEN payment_amount < 0 THEN 'Negative payment' ELSE NULL END
        FROM raw.payments WHERE payment_id IS NOT NULL
        ORDER BY payment_id;

        INSERT INTO staging.inventory
        SELECT DISTINCT ON (inventory_id) inventory_id, product_id, warehouse_id, available_quantity,
               reserved_quantity, damaged_quantity, snapshot_date, batch_id,
               CASE WHEN available_quantity < 0 OR reserved_quantity < 0 THEN 'Negative inventory' ELSE NULL END
        FROM raw.inventory WHERE inventory_id IS NOT NULL
        ORDER BY inventory_id;

        INSERT INTO staging.stores SELECT * FROM raw.stores ON CONFLICT DO NOTHING;
        INSERT INTO staging.warehouses SELECT * FROM raw.warehouses ON CONFLICT DO NOTHING;
        INSERT INTO staging.shipments SELECT * FROM raw.shipments ON CONFLICT DO NOTHING;

        INSERT INTO dimensions.dim_date
        SELECT to_char(d,'YYYYMMDD')::int, d, extract(day from d)::int,
               to_char(d,'Day'), extract(week from d)::int, extract(month from d)::int,
               to_char(d,'Month'), extract(quarter from d)::int, extract(year from d)::int,
               extract(month from d)::int,
               extract(quarter from d)::int,
               extract(year from d)::int,
               extract(isodow from d) IN (6,7),
               d IN (DATE '2024-01-01',DATE '2024-07-04',DATE '2025-01-01',DATE '2025-07-04',DATE '2026-01-01',DATE '2026-07-04')
        FROM generate_series(DATE '2023-01-01', DATE '2028-12-31', INTERVAL '1 day') d
        ON CONFLICT (date_key) DO NOTHING;

        INSERT INTO dimensions.dim_store(store_id,store_name,city,state,country,region,store_type)
        SELECT store_id,store_name,city,state,country,region,store_type FROM raw.stores
        ON CONFLICT (store_id) DO UPDATE SET store_name=EXCLUDED.store_name,region=EXCLUDED.region;

        INSERT INTO dimensions.dim_warehouse(warehouse_id,warehouse_name,location,warehouse_type)
        SELECT warehouse_id,warehouse_name,concat_ws(', ',city,state,country),warehouse_type FROM raw.warehouses
        ON CONFLICT (warehouse_id) DO UPDATE SET warehouse_name=EXCLUDED.warehouse_name;

        INSERT INTO dimensions.dim_payment_method(payment_method,payment_category)
        SELECT DISTINCT payment_method,
               CASE WHEN payment_method IN ('Credit Card','Debit Card') THEN 'Card' ELSE 'Digital' END
        FROM raw.payments ON CONFLICT DO NOTHING;

        INSERT INTO dimensions.dim_shipping_method(shipping_method,shipping_category)
        VALUES ('Ground','Standard'),('Express','Expedited'),('Two-Day','Expedited')
        ON CONFLICT DO NOTHING;

        INSERT INTO dimensions.dim_order_status(order_status,status_category)
        SELECT DISTINCT order_status,
               CASE WHEN order_status='Completed' THEN 'Closed'
                    WHEN order_status='Cancelled' THEN 'Closed' ELSE 'Open' END
        FROM raw.orders ON CONFLICT DO NOTHING;

        INSERT INTO dimensions.dim_geography(city,state,country,region,continent)
        SELECT DISTINCT city,state,country,region,'North America'
        FROM raw.stores ON CONFLICT DO NOTHING;
    """)

    # SCD Type 2 for customers. Type 1 attributes are deliberately Type 2 in this implementation.
    cursor.execute("""
        UPDATE dimensions.dim_customer d
        SET effective_end_date = CURRENT_DATE - 1, is_current = FALSE
        FROM staging.customers s
        WHERE d.customer_id=s.customer_id AND d.is_current
          AND d.record_hash IS DISTINCT FROM s.record_hash
          AND s.rejected_reason IS NULL;

        INSERT INTO dimensions.dim_customer
        (customer_id,customer_name,email,city,state,country,customer_segment,
         effective_start_date,effective_end_date,is_current,record_hash)
        SELECT s.customer_id, concat_ws(' ',s.first_name,s.last_name), s.email,
               s.city,s.state,s.country,s.customer_segment,CURRENT_DATE,NULL,TRUE,s.record_hash
        FROM staging.customers s
        WHERE s.rejected_reason IS NULL
          AND NOT EXISTS (
            SELECT 1 FROM dimensions.dim_customer d
            WHERE d.customer_id=s.customer_id AND d.is_current AND d.record_hash=s.record_hash
          );

        UPDATE dimensions.dim_product d
        SET product_name=p.product_name,category=c.category_name,subcategory='Subcategory '||p.subcategory_id,
            brand=p.brand,supplier_id=p.supplier_id
        FROM staging.products p
        LEFT JOIN raw.categories c ON c.category_id=p.category_id
        WHERE d.product_id=p.product_id AND d.is_current;

        INSERT INTO dimensions.dim_product
        (product_id,product_name,category,subcategory,brand,supplier_id,
         effective_start_date,effective_end_date,is_current,record_hash)
        SELECT p.product_id,p.product_name,c.category_name,'Subcategory '||p.subcategory_id,
               p.brand,p.supplier_id,CURRENT_DATE,NULL,TRUE,p.record_hash
        FROM staging.products p
        LEFT JOIN raw.categories c ON c.category_id=p.category_id
        WHERE p.rejected_reason IS NULL
          AND NOT EXISTS (
            SELECT 1 FROM dimensions.dim_product d
            WHERE d.product_id=p.product_id AND d.is_current
          );
    """)


def build_facts(cursor):
    cursor.execute("""
        TRUNCATE facts.fact_sales, facts.fact_orders, facts.fact_payments,
                 facts.fact_inventory_snapshot, facts.fact_shipments,
                 facts.fact_customer_activity, facts.fact_order_fulfillment_accumulating,
                 facts.fact_customer_promotion_participation;

        INSERT INTO facts.fact_sales
        (order_id,order_item_id,date_key,customer_key,product_key,store_key,
         quantity,unit_price,gross_sales_amount,discount_amount,net_sales_amount,cost_amount,profit_amount)
        SELECT oi.order_id,oi.order_item_id,to_char(o.order_date::date,'YYYYMMDD')::int,
               COALESCE(dc.customer_key,(SELECT customer_key FROM dimensions.dim_customer WHERE customer_id=-1)),
               COALESCE(dp.product_key,(SELECT product_key FROM dimensions.dim_product WHERE product_id=-1)),
               COALESCE(ds.store_key,(SELECT store_key FROM dimensions.dim_store WHERE store_id=-1)),
               oi.quantity,oi.unit_price,oi.quantity*oi.unit_price,oi.discount_amount,
               oi.line_total,oi.quantity*COALESCE(rp.unit_cost,0),
               oi.line_total-oi.quantity*COALESCE(rp.unit_cost,0)
        FROM staging.order_items oi
        JOIN staging.orders o ON o.order_id=oi.order_id
        LEFT JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        LEFT JOIN dimensions.dim_product dp ON dp.product_id=oi.product_id AND dp.is_current
        LEFT JOIN dimensions.dim_store ds ON ds.store_id=o.store_id
        LEFT JOIN raw.products rp ON rp.product_id=oi.product_id
        WHERE oi.rejected_reason IS NULL ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_orders
        (order_id,date_key,customer_key,store_key,order_status_key,total_items,subtotal,
         discount_amount,tax_amount,shipping_amount,total_amount)
        SELECT o.order_id,to_char(o.order_date::date,'YYYYMMDD')::int,
               COALESCE(dc.customer_key,(SELECT customer_key FROM dimensions.dim_customer WHERE customer_id=-1)),
               COALESCE(ds.store_key,(SELECT store_key FROM dimensions.dim_store WHERE store_id=-1)),
               dos.order_status_key,
               COUNT(oi.order_item_id),o.subtotal,o.discount_amount,o.tax_amount,o.shipping_amount,o.total_amount
        FROM staging.orders o
        LEFT JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        LEFT JOIN dimensions.dim_store ds ON ds.store_id=o.store_id
        LEFT JOIN dimensions.dim_order_status dos ON dos.order_status=o.order_status
        LEFT JOIN staging.order_items oi ON oi.order_id=o.order_id
        WHERE o.rejected_reason IS NULL
        GROUP BY o.order_id,o.order_date,dc.customer_key,ds.store_key,dos.order_status_key,
                 o.subtotal,o.discount_amount,o.tax_amount,o.shipping_amount,o.total_amount
        ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_payments
        (payment_id,order_id,date_key,customer_key,payment_method_key,payment_amount,payment_status)
        SELECT p.payment_id,p.order_id,to_char(p.transaction_date::date,'YYYYMMDD')::int,
               COALESCE(dc.customer_key,(SELECT customer_key FROM dimensions.dim_customer WHERE customer_id=-1)),
               dpm.payment_method_key,p.payment_amount,p.payment_status
        FROM staging.payments p
        JOIN staging.orders o ON o.order_id=p.order_id
        LEFT JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        LEFT JOIN dimensions.dim_payment_method dpm ON dpm.payment_method=p.payment_method
        WHERE p.rejected_reason IS NULL ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_inventory_snapshot
        (date_key,product_key,warehouse_key,available_quantity,reserved_quantity,damaged_quantity,total_quantity)
        SELECT to_char(i.snapshot_date,'YYYYMMDD')::int,
               COALESCE(dp.product_key,(SELECT product_key FROM dimensions.dim_product WHERE product_id=-1)),
               dw.warehouse_key,i.available_quantity,i.reserved_quantity,i.damaged_quantity,
               i.available_quantity+i.reserved_quantity+i.damaged_quantity
        FROM staging.inventory i
        LEFT JOIN dimensions.dim_product dp ON dp.product_id=i.product_id AND dp.is_current
        JOIN dimensions.dim_warehouse dw ON dw.warehouse_id=i.warehouse_id
        WHERE i.rejected_reason IS NULL ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_shipments
        (shipment_id,order_id,customer_key,warehouse_key,shipping_date_key,delivery_date_key,
         shipping_method_key,delivery_duration_days)
        SELECT s.shipment_id,s.order_id,
               COALESCE(dc.customer_key,(SELECT customer_key FROM dimensions.dim_customer WHERE customer_id=-1)),
               dw.warehouse_key,to_char(s.shipping_date,'YYYYMMDD')::int,
               CASE WHEN s.delivery_date IS NULL THEN NULL ELSE to_char(s.delivery_date,'YYYYMMDD')::int END,
               dsm.shipping_method_key,s.delivery_date-s.shipping_date
        FROM staging.shipments s
        JOIN staging.orders o ON o.order_id=s.order_id
        LEFT JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        JOIN dimensions.dim_warehouse dw ON dw.warehouse_id=s.warehouse_id
        LEFT JOIN dimensions.dim_shipping_method dsm ON dsm.shipping_method=s.shipping_method
        ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_customer_activity(customer_key,date_key,activity_type,order_id,activity_count)
        SELECT dc.customer_key,to_char(o.order_date::date,'YYYYMMDD')::int,'Purchase',o.order_id,1
        FROM staging.orders o
        JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        ON CONFLICT DO NOTHING;

        INSERT INTO facts.fact_order_fulfillment_accumulating
        (order_id,customer_key,order_date_key,payment_date_key,processing_date_key,
         shipping_date_key,delivery_date_key,total_amount,fulfillment_status)
        SELECT o.order_id,dc.customer_key,to_char(o.order_date::date,'YYYYMMDD')::int,
               to_char(p.transaction_date::date,'YYYYMMDD')::int,
               CASE WHEN o.order_status IN ('Processing','Shipped','Completed') THEN to_char((o.order_date+INTERVAL '1 day')::date,'YYYYMMDD')::int END,
               to_char(s.shipping_date,'YYYYMMDD')::int,
               CASE WHEN s.delivery_date IS NULL THEN NULL ELSE to_char(s.delivery_date,'YYYYMMDD')::int END,
               o.total_amount,o.shipping_status
        FROM staging.orders o
        JOIN dimensions.dim_customer dc ON dc.customer_id=o.customer_id AND dc.is_current
        LEFT JOIN staging.payments p ON p.order_id=o.order_id
        LEFT JOIN staging.shipments s ON s.order_id=o.order_id
        ON CONFLICT (order_id) DO UPDATE SET
            payment_date_key=EXCLUDED.payment_date_key,
            processing_date_key=EXCLUDED.processing_date_key,
            shipping_date_key=EXCLUDED.shipping_date_key,
            delivery_date_key=EXCLUDED.delivery_date_key,
            fulfillment_status=EXCLUDED.fulfillment_status;

        INSERT INTO facts.fact_customer_promotion_participation(campaign_key,customer_key,date_key,participation_count)
        SELECT ((c.customer_id % 5)+1),c.customer_key,to_char(c.registration_date,'YYYYMMDD')::int,1
        FROM dimensions.dim_customer c
        WHERE c.is_current ON CONFLICT DO NOTHING;
    """)


def reconcile(cursor):
    cursor.execute("""
        INSERT INTO audit.reconciliation_history(run_id,source_name,target_name,source_count,target_count,difference_count,status)
        SELECT NULL,'raw.orders','facts.fact_orders',(SELECT COUNT(*) FROM staging.orders),(SELECT COUNT(*) FROM facts.fact_orders),
               (SELECT COUNT(*) FROM staging.orders)-(SELECT COUNT(*) FROM facts.fact_orders),
               CASE WHEN (SELECT COUNT(*) FROM staging.orders)=(SELECT COUNT(*) FROM facts.fact_orders) THEN 'PASS' ELSE 'FAIL' END;

        INSERT INTO audit.data_quality_results(test_name,table_name,result_status,failed_row_count,details)
        SELECT 'negative_quantity','staging.order_items',
               CASE WHEN COUNT(*)=0 THEN 'PASS' ELSE 'FAIL' END,COUNT(*),'quantity must be positive'
        FROM staging.order_items WHERE quantity<=0;

        INSERT INTO audit.data_quality_results(test_name,table_name,result_status,failed_row_count,details)
        SELECT 'orphan_sales_dimensions','facts.fact_sales',
               CASE WHEN COUNT(*)=0 THEN 'PASS' ELSE 'FAIL' END,COUNT(*),'unknown members are accepted only for late-arriving dimensions'
        FROM facts.fact_sales s
        WHERE s.customer_key=(SELECT customer_key FROM dimensions.dim_customer WHERE customer_id=-1)
           OR s.product_key=(SELECT product_key FROM dimensions.dim_product WHERE product_id=-1);

        UPDATE audit.table_freshness SET
          last_loaded_at=now(),
          freshness_minutes=0
        FROM (SELECT 'enterprise_dw' AS table_name) t
        WHERE audit.table_freshness.table_name=t.table_name;
    """)


def reporting(cursor):
    execute_file(cursor, PROJECT_ROOT / "sql" / "reporting" / "reporting_views.sql")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-dir", default=str(PROJECT_ROOT / "data" / "raw"))
    args = parser.parse_args()
    with connection() as conn:
        with conn.cursor() as cursor:
            initialize(cursor)
            load_raw(cursor, Path(args.raw_dir))
            build_staging_and_dimensions(cursor)
            build_facts(cursor)
            reconcile(cursor)
            reporting(cursor)
        conn.commit()
    print("Warehouse load completed successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"Warehouse load failed: {exc}", file=sys.stderr)
        raise

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_required_warehouse_ddl_files_exist():
    required = [
        "001_schemas.sql",
        "002_raw_tables.sql",
        "003_staging_integration.sql",
        "004_dimensions.sql",
        "005_facts.sql",
        "006_audit_bridge.sql",
    ]
    ddl = ROOT / "sql" / "ddl"
    assert all((ddl / name).is_file() for name in required)


def test_fact_grain_documentation_is_present():
    facts_sql = (ROOT / "sql" / "ddl" / "005_facts.sql").read_text(encoding="utf-8")
    assert "fact_sales" in facts_sql
    assert "fact_inventory_snapshot" in facts_sql
    assert "fact_order_fulfillment_accumulating" in facts_sql

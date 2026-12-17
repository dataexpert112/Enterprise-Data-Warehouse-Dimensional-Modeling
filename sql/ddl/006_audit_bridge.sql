CREATE TABLE IF NOT EXISTS audit.pipeline_runs (
    run_id UUID PRIMARY KEY,
    source_system TEXT,
    source_table TEXT,
    target_table TEXT,
    load_type TEXT,
    started_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    ended_at TIMESTAMPTZ,
    duration_ms BIGINT,
    source_record_count INTEGER DEFAULT 0,
    loaded_record_count INTEGER DEFAULT 0,
    rejected_record_count INTEGER DEFAULT 0,
    status TEXT,
    error_message TEXT
);

CREATE TABLE IF NOT EXISTS audit.data_quality_results (
    result_id BIGSERIAL PRIMARY KEY,
    run_id UUID,
    test_name TEXT NOT NULL,
    table_name TEXT,
    result_status TEXT NOT NULL,
    failed_row_count INTEGER NOT NULL DEFAULT 0,
    evaluated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    details TEXT
);

CREATE TABLE IF NOT EXISTS audit.reconciliation_history (
    reconciliation_id BIGSERIAL PRIMARY KEY,
    run_id UUID,
    source_name TEXT,
    target_name TEXT,
    source_count INTEGER,
    target_count INTEGER,
    difference_count INTEGER,
    status TEXT,
    checked_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit.table_freshness (
    table_name TEXT PRIMARY KEY,
    last_loaded_at TIMESTAMPTZ,
    latest_source_timestamp TIMESTAMPTZ,
    freshness_minutes INTEGER
);

CREATE TABLE IF NOT EXISTS audit.quarantine (
    quarantine_id BIGSERIAL PRIMARY KEY,
    source_table TEXT,
    source_record_id TEXT,
    rejection_reason TEXT,
    payload JSONB,
    quarantined_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS integration.customer_campaign_bridge (
    customer_key BIGINT NOT NULL REFERENCES dimensions.dim_customer(customer_key),
    campaign_key BIGINT NOT NULL,
    campaign_name TEXT NOT NULL,
    campaign_start_date DATE,
    campaign_end_date DATE,
    weight NUMERIC(10,6) NOT NULL DEFAULT 1.0,
    PRIMARY KEY (customer_key, campaign_key)
);

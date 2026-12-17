import os
import pandas as pd
import psycopg
import streamlit as st


@st.cache_data(ttl=60)
def query(sql: str) -> pd.DataFrame:
    with psycopg.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        dbname=os.getenv("POSTGRES_DB", "enterprise_dw"),
        user=os.getenv("POSTGRES_USER", "warehouse"),
        password=os.getenv("POSTGRES_PASSWORD", "warehouse"),
    ) as conn:
        return pd.read_sql(sql, conn)


st.set_page_config(page_title="Enterprise Data Warehouse", layout="wide")
st.title("Enterprise Retail Data Warehouse")

tab1, tab2, tab3, tab4 = st.tabs(["Executive", "Customers", "Products", "Operations"])

with tab1:
    daily = query("SELECT * FROM reporting.executive_sales_overview ORDER BY full_date")
    c1,c2,c3 = st.columns(3)
    c1.metric("Gross Revenue", f"${daily.gross_revenue.sum():,.0f}")
    c2.metric("Net Revenue", f"${daily.net_revenue.sum():,.0f}")
    c3.metric("Gross Profit", f"${daily.gross_profit.sum():,.0f}")
    if not daily.empty:
        st.line_chart(daily.set_index("full_date")[["gross_revenue","net_revenue"]])

with tab2:
    customers = query("SELECT * FROM reporting.customer_segmentation ORDER BY customer_lifetime_value DESC")
    st.dataframe(customers, use_container_width=True)

with tab3:
    products = query("SELECT * FROM reporting.product_profitability ORDER BY net_revenue DESC LIMIT 25")
    st.bar_chart(products.set_index("product_name")["net_revenue"])

with tab4:
    fulfillment = query("SELECT fulfillment_status, COUNT(*) AS order_count FROM reporting.order_fulfillment GROUP BY fulfillment_status")
    st.dataframe(fulfillment, use_container_width=True)

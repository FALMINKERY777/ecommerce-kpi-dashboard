import streamlit as st
import pandas as pd
from data import make_data

st.set_page_config(page_title="E-Commerce KPI Dashboard", page_icon="📊", layout="wide")
st.title("📊 E-Commerce KPI Dashboard")
st.caption("Dummy order data • 750 records • Automatically generated")

df = make_data(750)

# Sidebar filter: the selected region is applied to every KPI and chart.
regions = ["All regions"] + sorted(df["region"].unique().tolist())
selected_region = st.sidebar.selectbox("Filter by region", regions)
filtered = df if selected_region == "All regions" else df[df["region"] == selected_region]

today = pd.Timestamp.today().normalize()
yesterday = today - pd.Timedelta(days=1)
yesterday_data = filtered[filtered["order_date"].dt.normalize() == yesterday]

revenue_yesterday = yesterday_data["revenue"].sum()
orders_yesterday = yesterday_data["order_id"].nunique()
average_order_value = revenue_yesterday / orders_yesterday if orders_yesterday else 0

st.subheader("Yesterday's business")
c1, c2, c3 = st.columns(3)
c1.metric("Total revenue", f"€{revenue_yesterday:,.2f}")
c2.metric("Number of orders", f"{orders_yesterday:,}")
c3.metric("Average order value", f"€{average_order_value:,.2f}")

st.caption(f"Current filter: {selected_region}. All figures and charts below use this filter.")

last_30_start = today - pd.Timedelta(days=30)
last_30 = filtered[
    (filtered["order_date"] >= last_30_start) &
    (filtered["order_date"] < today)
]
daily = last_30.groupby(last_30["order_date"].dt.date)["revenue"].sum().reset_index()
daily.columns = ["Date", "Revenue"]
daily = daily.set_index("Date").reindex(
    pd.date_range(last_30_start.date(), yesterday.date(), freq="D").date,
    fill_value=0
)
daily.index.name = "Date"

left, right = st.columns(2)
with left:
    st.subheader("Daily revenue – last 30 days")
    st.line_chart(daily["Revenue"])
with right:
    st.subheader("Revenue by product category")
    category_revenue = (
        last_30.groupby("category")["revenue"].sum().sort_values(ascending=False)
    )
    st.bar_chart(category_revenue)

with st.expander("View the generated order data"):
    st.write(f"Rows in dataset: **{len(df)}** (requirement: at least 500)")
    st.dataframe(filtered, use_container_width=True)

st.info("This dashboard uses generated dummy data, not real store transactions.")

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils import (
    TARGETS,
    build_insight,
    compute_kpis,
    filter_data,
    pct_delta,
    previous_period,
)

st.set_page_config(
    page_title="Executive BI Dashboard",
    page_icon="📊",
    layout="wide",
)

DATA_PATH = Path(__file__).parent / "data" / "retail_sales.csv"  # relative, no local paths


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


df_all = load_data(DATA_PATH)

# ----------------------------------------------------------------- Sidebar
st.sidebar.title("🎛️ Filters")

min_d, max_d = df_all["order_date"].min().date(), df_all["order_date"].max().date()
date_sel = st.sidebar.date_input(
    "Order date range", value=(min_d, max_d), min_value=min_d, max_value=max_d
)
regions = st.sidebar.multiselect(
    "Region", sorted(df_all["region"].unique()), default=sorted(df_all["region"].unique())
)
categories = st.sidebar.multiselect(
    "Category",
    sorted(df_all["category"].unique()),
    default=sorted(df_all["category"].unique()),
)
segments = st.sidebar.multiselect(
    "Customer segment",
    sorted(df_all["segment"].unique()),
    default=sorted(df_all["segment"].unique()),
)

# date_input returns a 1-tuple while the user is still picking the end date
if not isinstance(date_sel, (tuple, list)) or len(date_sel) != 2:
    st.info("Pick both a start and an end date to continue.")
    st.stop()

df = filter_data(df_all, date_sel, regions, categories, segments)

st.title("📊 Executive BI Dashboard")
st.caption("Retail sales performance · 2023–2025")

# Empty-state handling
if df.empty:
    st.warning(
        "No records match the current filters. Try widening the date range or "
        "selecting more regions, categories or segments."
    )
    st.stop()

# -------------------------------------------------------------------- KPIs
cur = compute_kpis(df)
prev = compute_kpis(previous_period(df_all, date_sel, regions, categories, segments))


def fmt_delta(c, p):
    d = pct_delta(c, p)
    return None if d is None else f"{d:+.1%} vs prev. period"


k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${cur['sales']:,.0f}", fmt_delta(cur["sales"], prev["sales"]))
k2.metric("Total Profit", f"${cur['profit']:,.0f}", fmt_delta(cur["profit"], prev["profit"]))
k3.metric(
    "Profit Margin",
    f"{cur['margin']:.1%}",
    f"{(cur['margin'] - TARGETS['profit_margin']) * 100:+.1f} pts vs {TARGETS['profit_margin']:.0%} target",
)
k4.metric("Orders", f"{cur['orders']:,}", fmt_delta(cur["orders"], prev["orders"]))
k5.metric(
    "Avg Discount",
    f"{cur['avg_discount']:.1%}",
    f"{(cur['avg_discount'] - TARGETS['avg_discount']) * 100:+.1f} pts vs {TARGETS['avg_discount']:.0%} cap",
    delta_color="inverse",
)

# ----------------------------------------------------------- Insight callout
st.info("💡 **Automated insight:** " + build_insight(df))

# ------------------------------------------------------------------ Visuals
tab1, tab2, tab3 = st.tabs(["📈 Trend", "📊 Comparison", "🔍 Relationship & Drilldown"])

with tab1:
    monthly = df.groupby("month", as_index=False)[["sales", "profit"]].sum()
    fig = px.line(
        monthly,
        x="month",
        y=["sales", "profit"],
        markers=True,
        title="Monthly Sales & Profit",
        labels={"value": "USD", "month": "Month", "variable": "Metric"},
    )
    fig.update_layout(hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    reg = df.groupby("region", as_index=False)[["sales", "profit"]].sum()
    fig_r = px.bar(
        reg.melt(id_vars="region", var_name="metric", value_name="USD"),
        x="region",
        y="USD",
        color="metric",
        barmode="group",
        title="Sales vs Profit by Region",
    )
    c1.plotly_chart(fig_r, use_container_width=True)

    sub = (
        df.groupby(["category", "sub_category"], as_index=False)["profit"]
        .sum()
        .sort_values("profit")
    )
    fig_s = px.bar(
        sub,
        x="profit",
        y="sub_category",
        color="category",
        orientation="h",
        title="Profit by Sub-Category",
    )
    c2.plotly_chart(fig_s, use_container_width=True)

with tab3:
    disc = (
        df.assign(discount_pct=(df["discount"] * 100).round().astype(int))
        .groupby("discount_pct", as_index=False)
        .agg(sales=("sales", "sum"), profit=("profit", "sum"), orders=("order_id", "count"))
    )
    disc["margin_pct"] = disc["profit"] / disc["sales"] * 100
    fig_d = px.scatter(
        disc,
        x="discount_pct",
        y="margin_pct",
        size="orders",
        title="Discount level vs Profit Margin (bubble = order count)",
        labels={"discount_pct": "Discount (%)", "margin_pct": "Profit margin (%)"},
        trendline="ols" if len(disc) > 2 else None,
    )
    st.plotly_chart(fig_d, use_container_width=True)

    st.subheader("Drill down")
    cat_pick = st.selectbox("Category", sorted(df["category"].unique()))
    drill = (
        df[df["category"] == cat_pick]
        .groupby(["sub_category", "region"], as_index=False)["sales"]
        .sum()
    )
    fig_t = px.treemap(
        drill, path=["sub_category", "region"], values="sales", title=f"{cat_pick}: sales split"
    )
    st.plotly_chart(fig_t, use_container_width=True)

# ----------------------------------------------------------------- Download
st.divider()
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=df.drop(columns=["month"]).to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales.csv",
    mime="text/csv",
)
with st.expander("Preview filtered data"):
    st.dataframe(df.head(200), use_container_width=True)

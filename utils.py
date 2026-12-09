"""Pure-pandas helpers (no Streamlit/Plotly imports) so the logic is easy to test."""
from __future__ import annotations

import pandas as pd

TARGETS = {"profit_margin": 0.12, "avg_discount": 0.15}


def filter_data(df, date_range, regions, categories, segments):
    """Apply sidebar selections to the dataframe."""
    start, end = date_range
    mask = (
        (df["order_date"] >= pd.Timestamp(start))
        & (df["order_date"] <= pd.Timestamp(end))
        & (df["region"].isin(regions))
        & (df["category"].isin(categories))
        & (df["segment"].isin(segments))
    )
    return df.loc[mask].copy()


def _safe_div(a, b):
    return a / b if b else 0.0


def compute_kpis(df):
    """Return the headline KPIs for a dataframe."""
    sales = float(df["sales"].sum())
    profit = float(df["profit"].sum())
    return {
        "sales": sales,
        "profit": profit,
        "margin": _safe_div(profit, sales),
        "orders": int(df["order_id"].nunique()),
        "avg_discount": float(df["discount"].mean()) if len(df) else 0.0,
    }


def previous_period(df_all, date_range, regions, categories, segments):
    """Same filters, shifted back by the length of the selected period."""
    start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])
    span = end - start + pd.Timedelta(days=1)
    prev_range = (start - span, start - pd.Timedelta(days=1))
    return filter_data(df_all, prev_range, regions, categories, segments)


def pct_delta(current, previous):
    """Percentage change; None when there is no baseline."""
    if previous in (0, None) or previous != previous:
        return None
    return (current - previous) / abs(previous)


def build_insight(df):
    """Auto-generated, plain-English insight for the current filter selection."""
    if df.empty:
        return "No data for the current selection."

    parts = []
    by_cat = df.groupby("category")[["sales", "profit"]].sum()
    top_cat = by_cat["sales"].idxmax()
    parts.append(
        f"**{top_cat}** drives the most revenue "
        f"({by_cat.loc[top_cat, 'sales'] / by_cat['sales'].sum():.0%} of sales)."
    )

    losers = by_cat[by_cat["profit"] < 0]
    if not losers.empty:
        names = ", ".join(f"**{c}**" for c in losers.index)
        parts.append(f"⚠️ {names} is losing money (negative total profit).")

    def money(v):
        return f"-${abs(v):,.0f}" if v < 0 else f"${v:,.0f}"

    by_sub = df.groupby("sub_category")["profit"].sum().sort_values()
    if len(by_sub) > 1:
        parts.append(
            f"Best sub-category: **{by_sub.index[-1]}** "
            f"({money(by_sub.iloc[-1])} profit); weakest: **{by_sub.index[0]}** "
            f"({money(by_sub.iloc[0])})."
        )

    heavy = df[df["discount"] >= 0.3]
    if len(heavy) > 0 and len(heavy) < len(df):
        m_heavy = _safe_div(heavy["profit"].sum(), heavy["sales"].sum())
        light = df[df["discount"] < 0.3]
        m_light = _safe_div(light["profit"].sum(), light["sales"].sum())
        parts.append(
            f"Orders discounted ≥30% have a **{m_heavy:.1%}** margin vs "
            f"**{m_light:.1%}** for the rest."
        )

    by_region = df.groupby("region")["profit"].sum()
    parts.append(f"Most profitable region: **{by_region.idxmax()}**.")
    return " ".join(parts)

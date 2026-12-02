import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


SNAPSHOT = Path(__file__).parent / "results" / "inventory_risk.json"
LABELS = {
    "region": "Region",
    "dc_id": "Distribution center",
    "sku_id": "SKU",
    "risk_level": "Risk level",
    "shortage_qty": "Shortage (units)",
    "on_hand_qty": "On hand (units)",
    "daily_demand": "Daily demand (units)",
    "reorder_point": "Reorder point (units)",
    "days_of_cover": "Days of cover",
}
RISK_COLORS = {
    "CRITICAL": "#a9354b",
    "HIGH": "#c07616",
    "MEDIUM": "#6977a8",
    "LOW": "#4d8599",
    "NORMAL": "#387d71",
}


def load_snapshot():
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    records = snapshot["rows"]
    if len(records) != snapshot["row_count"]:
        raise ValueError("The recorded row count differs from the number of saved rows.")
    frame = pd.DataFrame(records) if records else pd.DataFrame(columns=LABELS)
    frame = frame.loc[:, list(LABELS)]
    for field in ("shortage_qty", "on_hand_qty", "daily_demand", "reorder_point", "days_of_cover"):
        frame[field] = pd.to_numeric(frame[field], errors="raise")
    retrieved = datetime.fromisoformat(snapshot["retrieved_at"])
    return frame, retrieved


def show_chart(figure):
    figure.update_layout(
        font_family="Inter, sans-serif",
        margin=dict(l=0, r=24, t=12, b=0),
        height=320,
        legend_title_text="",
        legend=dict(orientation="h", yanchor="top", y=-0.2),
    )
    figure.update_xaxes(fixedrange=True)
    figure.update_yaxes(fixedrange=True)
    st.plotly_chart(figure, width="stretch", config={"displayModeBar": False})


st.set_page_config(page_title="Inventory risk", layout="wide")
st.title("Inventory risk")
try:
    inventory, retrieved_at = load_snapshot()
except (OSError, ValueError, KeyError, TypeError) as error:
    st.error(f"Could not load the Genie inventory snapshot. {error}")
    st.stop()

st.caption(
    f"Supply-chain Genie · Retrieved {retrieved_at:%d %b %Y at %H:%M %Z} · "
    f"{inventory['region'].nunique()} regions · {inventory['dc_id'].nunique()} distribution centers"
)
regions = sorted(inventory["region"].dropna().unique())
risk_levels = sorted(
    inventory["risk_level"].dropna().unique(),
    key=lambda value: (list(RISK_COLORS).index(value) if value in RISK_COLORS else len(RISK_COLORS), value),
)
region_col, risk_col = st.columns(2)
selected_regions = region_col.multiselect("Region", regions, placeholder="All regions")
selected_risks = risk_col.multiselect("Risk level", risk_levels, placeholder="All risk levels")
filtered = inventory
if selected_regions:
    filtered = filtered[filtered["region"].isin(selected_regions)]
if selected_risks:
    filtered = filtered[filtered["risk_level"].isin(selected_risks)]

shortage_col, critical_col, high_col = st.columns(3)
shortage_col.metric("Total shortage (units)", f"{filtered['shortage_qty'].sum():,.0f}", border=True)
for column, risk in [(critical_col, "CRITICAL"), (high_col, "HIGH")]:
    count = filtered.loc[filtered["risk_level"] == risk, "dc_id"].nunique()
    column.metric(
        f"{risk.title()}-risk centers",
        f"{count:,}",
        border=True,
        help=f"Distinct centers with at least one {risk.lower()}-risk SKU in the current selection.",
    )

if filtered.empty:
    st.info("No inventory records match this selection. Clear a filter to see more records.")
    st.stop()

left, right = st.columns(2)
with left.container(border=True):
    st.subheader("Shortage by distribution center")
    by_center = (
        filtered.groupby("dc_id", as_index=False)["shortage_qty"]
        .sum()
        .sort_values(["shortage_qty", "dc_id"], ascending=[False, True])
    )
    bars = px.bar(
        by_center,
        x="shortage_qty",
        y="dc_id",
        orientation="h",
        labels=LABELS,
        text="shortage_qty",
        color_discrete_sequence=["#31658a"],
    )
    bars.update_yaxes(title=None, autorange="reversed", type="category")
    bars.update_traces(textposition="outside", cliponaxis=False, hovertemplate="%{y}<br>%{x:,} units<extra></extra>")
    bars.update_xaxes(rangemode="tozero")
    show_chart(bars)

with right.container(border=True):
    st.subheader("Inventory risk by region")
    by_region = filtered.groupby(["region", "risk_level"]).size().reset_index(name="records")
    risk_chart = px.bar(
        by_region,
        x="region",
        y="records",
        color="risk_level",
        barmode="stack",
        category_orders={"risk_level": risk_levels},
        color_discrete_map=RISK_COLORS,
        labels={**LABELS, "records": "SKU records"},
        text="records",
    )
    risk_chart.update_xaxes(title=None)
    risk_chart.update_yaxes(tickformat=",d", dtick=1 if by_region.groupby("region")["records"].sum().max() <= 10 else None)
    show_chart(risk_chart)

st.subheader("SKU-level inventory")
detail = filtered.sort_values(["shortage_qty", "region", "dc_id", "sku_id"], ascending=[False, True, True, True])
st.dataframe(
    detail,
    hide_index=True,
    width="stretch",
    column_config={**LABELS, "days_of_cover": st.column_config.NumberColumn("Days of cover", format="%.2f")},
)

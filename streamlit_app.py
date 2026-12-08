"""Interactive Streamlit demo for E-Commerce SKU Sentinel."""

import pandas as pd
import streamlit as st

from src.analyzer import analyze_skus

st.set_page_config(
    page_title="E-Commerce SKU Sentinel | Live Risk Simulator",
    page_icon="🛡️",
    layout="wide",
)

st.title("🛡️ E-Commerce SKU Sentinel — Live Inventory & Margin Risk Simulator")
st.caption(
    "Interactive browser demo powered directly by `src/analyzer.py` and `data/sample_raw_sku_data.csv` "
    "(generic sample data only — no private Google Sheet IDs or credentials)."
)


@st.cache_data
def load_sample_data() -> pd.DataFrame:
    return pd.read_csv("data/sample_raw_sku_data.csv")


raw_df = load_sample_data()

# Sidebar controls
st.sidebar.header("⚙️ Run Parameters")
baseline_minutes = st.sidebar.number_input(
    "Manual Review Baseline (mins/run)", min_value=5.0, max_value=60.0, value=15.0, step=1.0
)
if st.sidebar.button("Reset Sample Data"):
    st.cache_data.clear()
    st.rerun()

st.subheader("1. Raw_SKU_Data (Edit Values Below to Test Rules & Edge Cases)")
edited_df = st.data_editor(raw_df, use_container_width=True, num_rows="dynamic")

try:
    exceptions_df = analyze_skus(edited_df)

    # Round display metrics cleanly for readability
    display_df = exceptions_df.copy()
    display_df["daily_velocity"] = display_df["daily_velocity"].round(2)
    display_df["days_of_supply"] = display_df["days_of_supply"].round(1)
    display_df["net_margin_pct"] = display_df["net_margin_pct"].round(2)
    monthly_hours_saved = round(((baseline_minutes - 0.05) * 30) / 60.0, 2)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Rows Processed", len(edited_df))
    c2.metric("Exceptions Flagged", len(display_df))
    c3.metric(
        "Reorder Alerts",
        int(display_df["flag_status"].str.contains("REORDER").sum()),
    )
    c4.metric("Est. Monthly Hours Saved", f"{monthly_hours_saved} hrs")

    st.subheader("2. Action_Exceptions Queue (Routed for Immediate Review)")
    if display_df.empty:
        st.success("All SKUs are HEALTHY — no stockout or margin exceptions detected.")
    else:
        st.dataframe(display_df, use_container_width=True)

except ValueError as err:
    st.error(f"Validation Error caught by `src/analyzer.py`: {err}")
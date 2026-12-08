"""
Marketing Campaign Dashboard (Streamlit)

Run with:
    streamlit run dashboard.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

# Path to the cleaned KPI file (raw string so the backslashes are kept as-is)
DATA_PATH = Path(r"D:\Depi Project\campaigns_kpis.csv")

st.set_page_config(page_title="Marketing Campaign Dashboard", page_icon="📊", layout="wide")


# ----------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    """Load the CSV and make sure each column has a sensible type."""
    df = pd.read_csv(path)

    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    numeric_cols = [
        "impressions", "clicks", "leads", "conversions",
        "spend", "ctr", "conversion_rate", "cpl",
    ]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def fmt_number(value, prefix: str = "", suffix: str = "", decimals: int = 0) -> str:
    """Format a number for display; return 'N/A' if it is missing."""
    if pd.isna(value):
        return "N/A"
    return f"{prefix}{value:,.{decimals}f}{suffix}"


# ----------------------------------------------------------------------
# Page header
# ----------------------------------------------------------------------
st.title("📊 Marketing Campaign Dashboard")
st.write(
    "Explore campaign performance across channels. Use the sidebar filters to "
    "focus on a specific channel or campaign and compare leads, spend and key KPIs."
)

try:
    data = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(f"Could not find the data file at: {DATA_PATH}")
    st.stop()
except Exception as exc:  # unexpected read/parse problems
    st.error(f"Failed to load the data: {exc}")
    st.stop()

# ----------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------
st.sidebar.header("Filters")

channel_options = ["All"] + sorted(data["channel"].dropna().unique().tolist())
selected_channel = st.sidebar.selectbox("Channel", channel_options)

# Campaign options only show campaigns that exist in the chosen channel
campaign_pool = data if selected_channel == "All" else data[data["channel"] == selected_channel]
campaign_options = ["All"] + sorted(campaign_pool["campaign_name"].dropna().unique().tolist())
selected_campaign = st.sidebar.selectbox("Campaign", campaign_options)

# Apply filters
filtered = data.copy()
if selected_channel != "All":
    filtered = filtered[filtered["channel"] == selected_channel]
if selected_campaign != "All":
    filtered = filtered[filtered["campaign_name"] == selected_campaign]

# Stop early (safely) if nothing matches
if filtered.empty:
    st.warning("No data matches the selected filters.")
    st.stop()

# ----------------------------------------------------------------------
# KPI cards
# ----------------------------------------------------------------------
# sum() ignores missing values; mean() returns NaN if every value is missing
total_impressions = filtered["impressions"].sum()
total_clicks = filtered["clicks"].sum()
total_leads = filtered["leads"].sum()
total_spend = filtered["spend"].sum()
avg_ctr = filtered["ctr"].mean()
avg_cpl = filtered["cpl"].mean()

c1, c2, c3 = st.columns(3)
c4, c5, c6 = st.columns(3)

c1.metric("Total Impressions", fmt_number(total_impressions))
c2.metric("Total Clicks", fmt_number(total_clicks))
c3.metric("Total Leads", fmt_number(total_leads))
c4.metric("Total Spend", fmt_number(total_spend, prefix="$", decimals=2))
c5.metric("Average CTR", fmt_number(avg_ctr, suffix="%", decimals=2))
c6.metric("Average CPL", fmt_number(avg_cpl, prefix="$", decimals=2))

st.divider()

# ----------------------------------------------------------------------
# Charts: leads and spend
# ----------------------------------------------------------------------
st.subheader("Leads and Spend Comparison")

group_label = st.radio("Compare by", ["Channel", "Campaign"], horizontal=True)
group_col = "channel" if group_label == "Channel" else "campaign_name"

grouped = filtered.groupby(group_col, as_index=True)[["leads", "spend"]].sum()

left, right = st.columns(2)
with left:
    st.markdown(f"**Total Leads by {group_label}**")
    st.bar_chart(grouped["leads"])
with right:
    st.markdown(f"**Total Spend by {group_label}**")
    st.bar_chart(grouped["spend"])

st.divider()

# ----------------------------------------------------------------------
# Data table
# ----------------------------------------------------------------------
st.subheader("Filtered Data")

table = filtered.sort_values("date").copy()
table["date"] = table["date"].dt.strftime("%Y-%m-%d")  # clean date display

st.dataframe(
    table,
    use_container_width=True,
    hide_index=True,
    column_config={
        "campaign_name": "Campaign",
        "channel": "Channel",
        "date": "Date",
        "impressions": st.column_config.NumberColumn("Impressions", format="%d"),
        "clicks": st.column_config.NumberColumn("Clicks", format="%d"),
        "leads": st.column_config.NumberColumn("Leads", format="%d"),
        "conversions": st.column_config.NumberColumn("Conversions", format="%d"),
        "spend": st.column_config.NumberColumn("Spend", format="$%.2f"),
        "ctr": st.column_config.NumberColumn("CTR (%)", format="%.2f"),
        "conversion_rate": st.column_config.NumberColumn("Conv. Rate (%)", format="%.2f"),
        "cpl": st.column_config.NumberColumn("CPL", format="$%.2f"),
    },
)

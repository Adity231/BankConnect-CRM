
from seed_demo_data import seed_demo_data
from styles import apply_custom_styles, dashboard_banner
from database import get_leads, get_interactions
from database import initialize_database, get_customers
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="BankConnect CRM",
    page_icon="🏦",
    layout="wide"
)

apply_custom_styles()

# Load dataset
# Initialize SQLite database
initialize_database()

seed_demo_data()

# Load customer records from database
df = get_customers()

# Sidebar
st.sidebar.title("🏦 BankConnect")
st.sidebar.caption("Relationship Manager Portal")
st.sidebar.divider()
st.sidebar.info("Banking CRM & Customer Intelligence System")
st.sidebar.success("Database Connected")
st.sidebar.caption(f"{len(df):,} customer records available")

# Main heading
dashboard_banner()

# Calculate KPIs
total_customers = len(df)
active_customers = int(df["IsActiveMember"].sum())
churned_customers = int(df["Exited"].sum())
retention_rate = (1 - df["Exited"].mean()) * 100

# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Customers", f"{total_customers:,}")
col2.metric("Active Customers", f"{active_customers:,}")
col3.metric("Churned Customers", f"{churned_customers:,}")
col4.metric("Retention Rate", f"{retention_rate:.2f}%")

st.divider()

# Customer analytics
col1, col2 = st.columns(2)

with col1:
    st.subheader("Customer Retention")

    retention = pd.DataFrame({
        "Status": ["Retained", "Churned"],
        "Customers": [
            total_customers - churned_customers,
            churned_customers
        ]
    })

    fig = px.pie(
        retention,
        names="Status",
        values="Customers",
        hole=0.65,
        color="Status",
        color_discrete_map={
            "Retained": "#258778",
            "Churned": "#B85C32"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Customers by Geography")

    geography = (
        df["Geography"]
        .value_counts()
        .reset_index()
    )

    geography.columns = ["Country", "Customers"]

    fig = px.bar(
        geography,
        x="Country",
        y="Customers",
        color_discrete_sequence=["#B85C32"],
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Banking product analysis
col3, col4 = st.columns(2)

with col3:
    st.subheader("Banking Product Holdings")

    products = (
        df["NumOfProducts"]
        .value_counts()
        .sort_index()
        .reset_index()
    )

    products.columns = ["Number of Products", "Customers"]

    fig = px.bar(
        products,
        x="Number of Products",
        y="Customers",
        color_discrete_sequence=["#172B42"],
        text_auto=True
    )

    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.subheader("Customer Age Distribution")

    fig = px.histogram(
        df,
        x="Age",
        nbins=20,
        color_discrete_sequence=["#258778"]
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()


# =========================
# CRM BUSINESS PERFORMANCE
# =========================

st.divider()

st.subheader("CRM Business Performance")

leads = get_leads()
interactions = get_interactions()

total_leads = len(leads)

converted = int(
    (leads["status"] == "Converted").sum()
)

open_leads = int(
    leads["status"].isin([
        "New",
        "Contacted",
        "Interested"
    ]).sum()
)

pending_followups = int(
    (
        interactions["status"] == "Pending"
    ).sum()
)

conversion_rate = (
    converted / total_leads * 100
    if total_leads > 0 else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Sales Leads", total_leads)

c2.metric("Open Opportunities", open_leads)

c3.metric("Converted Leads", converted)

c4.metric(
    "Conversion Rate",
    f"{conversion_rate:.2f}%"
)

c5.metric(
    "Pending Follow-ups",
    pending_followups
)

if not leads.empty:

    pipeline = (
        leads["status"]
        .value_counts()
        .reindex(
            [
                "New",
                "Contacted",
                "Interested",
                "Converted",
                "Lost"
            ],
            fill_value=0
        )
        .reset_index()
    )

    pipeline.columns = [
        "Stage", "Leads"
    ]

    fig = px.bar(
        pipeline,
        x="Stage",
        y="Leads",
        color="Stage",
        text_auto=True,
        title="Sales Pipeline Overview"
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# Customer records
st.subheader("Customer Portfolio")

search = st.text_input(
    "Search Customer",
    placeholder="Enter customer ID or surname"
)

filtered_df = df.copy()

if search:
    filtered_df = df[
        df["CustomerId"].astype(str).str.contains(
            search, regex=False
        )
        |
        df["Surname"].str.contains(
            search, case=False, regex=False, na=False
        )
    ]

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

st.caption(f"Showing {len(filtered_df):,} customer records")

# Download report
st.download_button(
    label="Download Customer Report",
    data=filtered_df.to_csv(index=False),
    file_name="customer_report.csv",
    mime="text/csv"
)

st.divider()
st.caption("BankConnect CRM | Academic Demonstration Project")

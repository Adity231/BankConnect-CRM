
from styles import apply_custom_styles
import streamlit as st
import pandas as pd
import plotly.express as px

from database import initialize_database, get_customers
from analytics import segment_customers

st.set_page_config(
    page_title="Customer Segmentation",
    page_icon="📊",
    layout="wide"
)
apply_custom_styles()

initialize_database()

df = segment_customers(get_customers())

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

st.title("📊 Customer Segmentation")

st.caption(
    "Identify customer segments and develop "
    "targeted relationship strategies"
)

# KPI cards
c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "High Value",
    f"{(df['Segment'] == 'High Value').sum():,}"
)

c2.metric(
    "Growth Potential",
    f"{(df['Segment'] == 'Growth Potential').sum():,}"
)

c3.metric(
    "Inactive Customers",
    f"{(df['Segment'] == 'Inactive').sum():,}"
)

c4.metric(
    "New Customers",
    f"{(df['Segment'] == 'New Customer').sum():,}"
)

st.divider()

# Segment distribution
segment_counts = (
    df["Segment"]
    .value_counts()
    .reset_index()
)

segment_counts.columns = [
    "Segment",
    "Customers"
]

col1, col2 = st.columns(2)

with col1:

    st.subheader("Customer Distribution")

    fig = px.pie(
        segment_counts,
        names="Segment",
        values="Customers",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    st.subheader("Customers by Segment")

    fig = px.bar(
        segment_counts,
        x="Segment",
        y="Customers",
        color="Segment",
        text_auto=True
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# Segment financial analysis
st.subheader("Segment Performance Analysis")

summary = df.groupby("Segment").agg(
    Customers=("CustomerId", "count"),
    Average_Balance=("Balance", "mean"),
    Total_Balance=("Balance", "sum"),
    Average_Tenure=("Tenure", "mean"),
    Average_Products=("NumOfProducts", "mean")
).reset_index()

st.dataframe(
    summary.round(2),
    use_container_width=True,
    hide_index=True
)

fig = px.bar(
    summary,
    x="Segment",
    y="Total_Balance",
    color="Segment",
    title="Portfolio Balance by Segment"
)

fig.update_layout(showlegend=False)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.divider()

# Relationship strategies
st.subheader("Relationship Management Strategy")

strategies = pd.DataFrame({
    "Segment": [
        "High Value",
        "Growth Potential",
        "Inactive",
        "New Customer",
        "Regular",
        "Churned"
    ],
    "Recommended Strategy": [
        "Priority service and relationship review",
        "Explore additional banking needs",
        "Customer reactivation and feedback",
        "Onboarding and product awareness",
        "Maintain engagement and service quality",
        "Analyze historical churn reasons"
    ]
})

st.dataframe(
    strategies,
    use_container_width=True,
    hide_index=True
)

st.divider()

# Filter customers
st.subheader("Segment-wise Customer Directory")

selected = st.selectbox(
    "Select Customer Segment",
    ["All"] + sorted(
        df["Segment"].unique().tolist()
    )
)

filtered = df.copy()

if selected != "All":

    filtered = filtered[
        filtered["Segment"] == selected
    ]

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(filtered):,} customers"
)

st.download_button(
    "Download Segment Report",
    data=filtered.to_csv(index=False),
    file_name="customer_segments.csv",
    mime="text/csv"
)

st.caption(
    "Segmentation uses illustrative business rules "
    "for academic demonstration."
)

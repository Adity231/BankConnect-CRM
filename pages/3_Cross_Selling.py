
from styles import apply_custom_styles
from database import add_lead, get_leads
import streamlit as st
import pandas as pd
import plotly.express as px

from database import initialize_database, get_customers
from analytics import generate_recommendations

st.set_page_config(
    page_title="Cross-Selling Opportunities",
    page_icon="🎯",
    layout="wide"
)
apply_custom_styles()

initialize_database()

df = get_customers()

opportunities = generate_recommendations(df)

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

st.title("🎯 Cross-Selling Opportunities")

st.caption(
    "Identify potential product opportunities "
    "and strengthen customer relationships"
)

# KPI cards
c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Opportunities",
    f"{len(opportunities):,}"
)

c2.metric(
    "Potential Customers",
    f"{opportunities['CustomerId'].nunique():,}"
)

c3.metric(
    "High Priority",
    f"{(opportunities['Priority'] == 'High').sum():,}"
)

c4.metric(
    "Product Categories",
    opportunities["Product"].nunique()
)

st.divider()

# Opportunity analysis
col1, col2 = st.columns(2)

with col1:

    st.subheader("Product Opportunities")

    counts = (
        opportunities["Product"]
        .value_counts()
        .reset_index()
    )

    counts.columns = [
        "Product",
        "Opportunities"
    ]

    fig = px.bar(
        counts,
        x="Opportunities",
        y="Product",
        orientation="h",
        color_discrete_sequence=["#B85C32"],
        text_auto=True
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    st.subheader("Opportunity Priority")

    priority = (
        opportunities["Priority"]
        .value_counts()
        .reset_index()
    )

    priority.columns = [
        "Priority",
        "Opportunities"
    ]

    fig = px.pie(
        priority,
        names="Priority",
        values="Opportunities",
        hole=0.6,
        color="Priority",
        color_discrete_map={
            "High": "#258778",
            "Medium": "#B85C32"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# Opportunity filters
st.subheader("Customer Opportunity Directory")

col1, col2, col3 = st.columns(3)

with col1:

    product = st.selectbox(
        "Product Opportunity",
        ["All"] + sorted(
            opportunities["Product"]
            .unique().tolist()
        )
    )

with col2:

    priority = st.selectbox(
        "Priority",
        ["All", "High", "Medium"]
    )

with col3:

    search = st.text_input(
        "Search Customer",
        placeholder="Customer ID or surname"
    )

filtered = opportunities.copy()

if product != "All":

    filtered = filtered[
        filtered["Product"] == product
    ]

if priority != "All":

    filtered = filtered[
        filtered["Priority"] == priority
    ]

if search:

    filtered = filtered[
        filtered["CustomerId"].astype(str)
        .str.contains(search, regex=False)
        |
        filtered["Surname"].str.contains(
            search,
            case=False,
            regex=False,
            na=False
        )
    ]

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing {len(filtered):,} opportunities"
)

st.download_button(
    "Download Opportunity Report",
    data=filtered.to_csv(index=False),
    file_name="cross_selling_opportunities.csv",
    mime="text/csv"
)

st.divider()

# Individual customer recommendations
st.subheader("Individual Customer Opportunities")

customer_id = st.selectbox(
    "Select Customer ID",
    df["CustomerId"].tolist()
)

customer_opportunities = opportunities[
    opportunities["CustomerId"] == customer_id
]

if customer_opportunities.empty:

    st.info(
        "No opportunities identified "
        "for this customer."
    )

else:

    for _, row in customer_opportunities.iterrows():

        with st.container(border=True):

            st.markdown(
                f"### {row['Product']}"
            )

            st.write(row["Reason"])

            st.write(
                f"**Priority:** {row['Priority']}"
            )

st.warning(
    "These are illustrative relationship opportunities, "
    "not credit approvals, investment advice or actual "
    "banking product eligibility decisions."
)

st.divider()

st.subheader("Convert Opportunity into Sales Lead")

if customer_opportunities.empty:

    st.info(
        "Select a customer with available "
        "opportunities to create a lead."
    )

else:

    selected_product = st.selectbox(
        "Select Product Opportunity",
        customer_opportunities[
            "Product"
        ].tolist(),
        key="opportunity_product"
    )

    opportunity = customer_opportunities[
        customer_opportunities["Product"]
        == selected_product
    ].iloc[0]

    st.write(
        "**Reason:**",
        opportunity["Reason"]
    )

    st.write(
        "**Priority:**",
        opportunity["Priority"]
    )

    if st.button(
        "Convert to Sales Lead",
        type="primary"
    ):

        existing_leads = get_leads()

        duplicate = existing_leads[
            (
                existing_leads["customer_id"]
                == int(customer_id)
            )
            &
            (
                existing_leads["product"]
                == selected_product
            )
            &
            (
                existing_leads["status"].isin([
                    "New",
                    "Contacted",
                    "Interested"
                ])
            )
        ]

        if not duplicate.empty:

            st.warning(
                "An open lead already exists "
                "for this opportunity."
            )

        else:

            add_lead(
                customer_id,
                selected_product,
                opportunity["Priority"],
                opportunity["Reason"]
            )

            st.success(
                "Opportunity converted into "
                "a sales lead successfully!"
            )

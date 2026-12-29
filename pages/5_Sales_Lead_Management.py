
from styles import apply_custom_styles
import streamlit as st
import pandas as pd
import plotly.express as px

from database import (
    initialize_database,
    get_customers,
    add_lead,
    update_lead,
    get_leads_with_customers
)

st.set_page_config(
    page_title="Sales Lead Management",
    page_icon="📈",
    layout="wide"
)
apply_custom_styles()
initialize_database()

customers = get_customers()
leads = get_leads_with_customers()

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

st.title("📈 Sales Lead Management")

st.caption(
    "Manage sales opportunities, track conversions "
    "and monitor business performance"
)

stages = [
    "New",
    "Contacted",
    "Interested",
    "Converted",
    "Lost"
]

priorities = ["Low", "Medium", "High"]

products = [
    "Savings Account",
    "Current Account",
    "Credit Card",
    "Fixed Deposit",
    "Recurring Deposit",
    "Personal Loan Enquiry",
    "Home Loan Enquiry",
    "Investment Services",
    "Insurance Enquiry",
    "Additional Banking Products",
    "Reactivation Campaign"
]

# =========================
# SUCCESS MESSAGE
# =========================

if "lead_message" in st.session_state:
    st.success(
        st.session_state.pop("lead_message")
    )

# =========================
# BUSINESS KPIs
# =========================

total = len(leads)

converted = int(
    (leads["status"] == "Converted").sum()
)

lost = int(
    (leads["status"] == "Lost").sum()
)

open_leads = int(
    leads["status"].isin([
        "New", "Contacted", "Interested"
    ]).sum()
)

conversion_rate = (
    converted / total * 100
    if total > 0 else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric("Total Leads", total)
c2.metric("Open Leads", open_leads)
c3.metric("Converted", converted)
c4.metric("Lost Leads", lost)

c5.metric(
    "Conversion Rate",
    f"{conversion_rate:.2f}%"
)

st.divider()

tab1, tab2, tab3 = st.tabs([
    "Sales Pipeline",
    "Create Lead",
    "Update Lead"
])

# =========================
# SALES PIPELINE
# =========================

with tab1:

    if leads.empty:

        st.info(
            "No sales leads available. "
            "Create your first lead."
        )

    else:

        counts = (
            leads["status"]
            .value_counts()
            .reindex(stages, fill_value=0)
            .reset_index()
        )

        counts.columns = [
            "Stage", "Leads"
        ]

        left, right = st.columns(2)

        with left:

            st.subheader("Current Sales Pipeline")

            fig = px.bar(
                counts,
                x="Stage",
                y="Leads",
                color="Stage",
                text_auto=True,
                color_discrete_map={
                    "New": "#42638a",
                    "Contacted": "#7B9DB9",
                    "Interested": "#F59E0B",
                    "Converted": "#258778",
                    "Lost": "#DC2626"
                }
            )

            fig.update_layout(
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            st.subheader("Product-wise Leads")

            product_counts = (
                leads["product"]
                .value_counts()
                .reset_index()
            )

            product_counts.columns = [
                "Product", "Leads"
            ]

            fig = px.bar(
                product_counts,
                x="Leads",
                y="Product",
                orientation="h",
                text_auto=True,
                color_discrete_sequence=[
                    "#B85C32"
                ]
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.divider()

        st.subheader("Sales Lead Directory")

        c1, c2 = st.columns(2)

        with c1:

            status_filter = st.selectbox(
                "Filter Status",
                ["All"] + stages
            )

        with c2:

            priority_filter = st.selectbox(
                "Filter Priority",
                ["All"] + priorities
            )

        filtered = leads.copy()

        if status_filter != "All":

            filtered = filtered[
                filtered["status"]
                == status_filter
            ]

        if priority_filter != "All":

            filtered = filtered[
                filtered["priority"]
                == priority_filter
            ]

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Sales Report",
            data=filtered.to_csv(index=False),
            file_name="sales_leads.csv",
            mime="text/csv"
        )

# =========================
# CREATE LEAD
# =========================

with tab2:

    st.subheader("Create New Sales Lead")

    eligible = customers[
        customers["Exited"] == 0
    ]

    customer_options = dict(zip(
        eligible["CustomerId"],
        eligible["Surname"]
    ))

    if eligible.empty:

        st.info("No retained customers available.")

    else:

        with st.form("create_lead_form"):

            customer_id = st.selectbox(
                "Select Customer",
                eligible["CustomerId"].tolist(),
                format_func=lambda x:
                    f"{x} - {customer_options[x]}"
            )

            product = st.selectbox(
                "Banking Product",
                products
            )

            priority = st.selectbox(
                "Priority",
                priorities,
                index=1
            )

            notes = st.text_area(
                "Lead Notes",
                placeholder=(
                    "Enter customer requirements "
                    "and discussion details"
                )
            )

            submitted = st.form_submit_button(
                "Create Sales Lead",
                type="primary"
            )

            if submitted:

                duplicate = leads[
                    (leads["customer_id"]
                     == customer_id)
                    &
                    (leads["product"]
                     == product)
                    &
                    (leads["status"].isin([
                        "New",
                        "Contacted",
                        "Interested"
                    ]))
                ]

                if not duplicate.empty:

                    st.warning(
                        "An open lead already exists "
                        "for this customer and product."
                    )

                else:

                    add_lead(
                        customer_id,
                        product,
                        priority,
                        notes
                    )

                    st.session_state[
                        "lead_message"
                    ] = "Sales lead created successfully!"

                    st.rerun()

# =========================
# UPDATE LEAD
# =========================

with tab3:

    st.subheader("Update Sales Lead")

    if leads.empty:

        st.info("No leads available.")

    else:

        lead_id = st.selectbox(
            "Select Lead ID",
            leads["lead_id"].tolist()
        )

        selected = leads[
            leads["lead_id"] == lead_id
        ].iloc[0]

        st.write(
            "**Customer:**",
            selected["Surname"]
        )

        st.write(
            "**Product:**",
            selected["product"]
        )

        with st.form(
            f"update_lead_{lead_id}"
        ):

            status = st.selectbox(
                "Lead Status",
                stages,
                index=stages.index(
                    selected["status"]
                )
            )

            priority = st.selectbox(
                "Priority",
                priorities,
                index=priorities.index(
                    selected["priority"]
                )
            )

            notes = st.text_area(
                "Notes",
                value=selected["notes"] or ""
            )

            submitted = st.form_submit_button(
                "Update Lead",
                type="primary"
            )

            if submitted:

                update_lead(
                    lead_id,
                    status,
                    priority,
                    notes
                )

                st.session_state[
                    "lead_message"
                ] = "Sales lead updated successfully!"

                st.rerun()

st.divider()

st.caption(
    "BankConnect CRM | Academic Demonstration Project"
)

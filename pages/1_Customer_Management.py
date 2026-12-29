
from styles import apply_custom_styles
import streamlit as st
import pandas as pd
import sqlite3

from database import (
    initialize_database,
    get_customers,
    get_customer,
    add_customer,
    update_customer
)

st.set_page_config(
    page_title="Customer Management",
    page_icon="👥",
    layout="wide"
)
apply_custom_styles()

initialize_database()
df = get_customers()

st.title("👥 Customer Management")
st.caption(
    "Manage customer portfolios and banking relationships"
)

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

# =========================
# KPI CARDS
# =========================

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Customers",
    f"{len(df):,}"
)

c2.metric(
    "Active Members",
    f"{int(df['IsActiveMember'].sum()):,}"
)

c3.metric(
    "Retained Customers",
    f"{int((df['Exited'] == 0).sum()):,}"
)

c4.metric(
    "Total Portfolio Balance",
    f"{df['Balance'].sum():,.0f}"
)

st.divider()

# =========================
# NAVIGATION TABS
# =========================

tab1, tab2, tab3, tab4 = st.tabs([
    "Customer Directory",
    "Customer Profile",
    "Add Customer",
    "Edit Customer"
])

# =========================
# CUSTOMER DIRECTORY
# =========================

with tab1:

    st.subheader("Customer Directory")

    search = st.text_input(
        "Search Customer",
        placeholder="Enter customer ID or surname"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        geography = st.selectbox(
            "Geography",
            ["All"] + sorted(
                df["Geography"].dropna().unique().tolist()
            )
        )

    with col2:
        activity = st.selectbox(
            "Activity Status",
            ["All", "Active", "Inactive"]
        )

    with col3:
        churn = st.selectbox(
            "Churn Status",
            ["All", "Retained", "Churned"]
        )

    filtered = df.copy()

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

    if geography != "All":
        filtered = filtered[
            filtered["Geography"] == geography
        ]

    if activity != "All":
        filtered = filtered[
            filtered["IsActiveMember"]
            == (1 if activity == "Active" else 0)
        ]

    if churn != "All":
        filtered = filtered[
            filtered["Exited"]
            == (1 if churn == "Churned" else 0)
        ]

    display_df = filtered.copy()

    display_df["IsActiveMember"] = (
        display_df["IsActiveMember"]
        .map({1: "Active", 0: "Inactive"})
    )

    display_df["Exited"] = (
        display_df["Exited"]
        .map({1: "Churned", 0: "Retained"})
    )

    display_df["HasCrCard"] = (
        display_df["HasCrCard"]
        .map({1: "Yes", 0: "No"})
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered):,} "
        f"of {len(df):,} customers"
    )

    st.download_button(
        "Download Customer Report",
        data=filtered.to_csv(index=False),
        file_name="customer_report.csv",
        mime="text/csv"
    )


# =========================
# CUSTOMER PROFILE
# =========================

with tab2:

    st.subheader("Individual Customer Profile")

    selected_id = st.selectbox(
        "Select Customer ID",
        df["CustomerId"].tolist(),
        key="profile_id"
    )

    customer = get_customer(selected_id).iloc[0]

    st.header(customer["Surname"])

    st.caption(
        f"Customer ID: {customer['CustomerId']} | "
        f"{customer['Geography']}"
    )

    if customer["Exited"] == 1:
        st.error("Customer Status: Churned")

    else:
        st.success("Customer Status: Retained")

    a, b, c, d = st.columns(4)

    a.metric(
        "Credit Score",
        int(customer["CreditScore"])
    )

    b.metric(
        "Account Balance",
        f"{customer['Balance']:,.2f}"
    )

    c.metric(
        "Relationship Tenure",
        f"{int(customer['Tenure'])} years"
    )

    d.metric(
        "Banking Products",
        int(customer["NumOfProducts"])
    )

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("Personal Information")

        st.write("**Surname:**", customer["Surname"])
        st.write("**Age:**", int(customer["Age"]))
        st.write("**Gender:**", customer["Gender"])
        st.write("**Geography:**", customer["Geography"])

    with right:

        st.subheader("Banking Information")

        st.write(
            "**Estimated Salary:**",
            f"{customer['EstimatedSalary']:,.2f}"
        )

        st.write(
            "**Credit Card:**",
            "Yes" if customer["HasCrCard"] else "No"
        )

        st.write(
            "**Active Member:**",
            "Yes" if customer["IsActiveMember"] else "No"
        )

        st.write(
            "**Number of Products:**",
            int(customer["NumOfProducts"])
        )


# =========================
# ADD CUSTOMER
# =========================

with tab3:

    st.subheader("Register New Customer")

    with st.form("add_customer_form"):

        col1, col2 = st.columns(2)

        with col1:

            customer_id = st.number_input(
                "Customer ID",
                min_value=1,
                value=int(df["CustomerId"].max()) + 1,
                step=1
            )

            surname = st.text_input("Surname")

            geography = st.selectbox(
                "Geography",
                ["France", "Germany", "Spain", "India"]
            )

            gender = st.selectbox(
                "Gender",
                ["Male", "Female", "Other"]
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=25
            )

            credit_score = st.number_input(
                "Credit Score",
                min_value=300,
                max_value=900,
                value=650
            )

        with col2:

            balance = st.number_input(
                "Account Balance",
                min_value=0.0,
                value=0.0
            )

            salary = st.number_input(
                "Estimated Annual Salary",
                min_value=0.0,
                value=0.0
            )

            tenure = st.number_input(
                "Tenure (Years)",
                min_value=0,
                max_value=80,
                value=0
            )

            products = st.number_input(
                "Number of Products",
                min_value=1,
                max_value=4,
                value=1
            )

            credit_card = st.checkbox("Has Credit Card")

            active = st.checkbox(
                "Active Member",
                value=True
            )

        submitted = st.form_submit_button(
            "Register Customer",
            type="primary"
        )

        if submitted:

            if not surname.strip():

                st.error("Please enter customer surname.")

            else:

                record = (
                    int(customer_id),
                    surname.strip(),
                    int(credit_score),
                    geography,
                    gender,
                    int(age),
                    int(tenure),
                    float(balance),
                    int(products),
                    int(credit_card),
                    int(active),
                    float(salary),
                    0
                )

                try:

                    add_customer(record)

                    st.session_state["customer_message"] = (
                        "Customer registered successfully!"
                    )

                    st.rerun()

                except sqlite3.IntegrityError:

                    st.error("Customer ID already exists.")


# =========================
# EDIT CUSTOMER
# =========================

with tab4:

    st.subheader("Update Customer Information")

    edit_id = st.selectbox(
        "Select Customer ID",
        df["CustomerId"].tolist(),
        key="edit_id"
    )

    existing = get_customer(edit_id).iloc[0]

    with st.form(f"edit_customer_form_{edit_id}"):

        col1, col2 = st.columns(2)

        with col1:

            surname = st.text_input(
                "Surname",
                value=existing["Surname"]
            )

            geography = st.text_input(
                "Geography",
                value=existing["Geography"]
            )

            gender = st.text_input(
                "Gender",
                value=existing["Gender"]
            )

            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=int(existing["Age"])
            )

            credit_score = st.number_input(
                "Credit Score",
                min_value=300,
                max_value=900,
                value=int(existing["CreditScore"])
            )

            tenure = st.number_input(
                "Tenure",
                min_value=0,
                max_value=80,
                value=int(existing["Tenure"])
            )

        with col2:

            balance = st.number_input(
                "Account Balance",
                min_value=0.0,
                value=float(existing["Balance"])
            )

            salary = st.number_input(
                "Estimated Annual Salary",
                min_value=0.0,
                value=float(existing["EstimatedSalary"])
            )

            products = st.number_input(
                "Number of Products",
                min_value=1,
                max_value=4,
                value=int(existing["NumOfProducts"])
            )

            credit_card = st.checkbox(
                "Has Credit Card",
                value=bool(existing["HasCrCard"])
            )

            active = st.checkbox(
                "Active Member",
                value=bool(existing["IsActiveMember"])
            )

            exited = st.checkbox(
                "Customer Churned",
                value=bool(existing["Exited"])
            )

        updated = st.form_submit_button(
            "Update Customer",
            type="primary"
        )

        if updated:

            if not surname.strip():

                st.error("Surname cannot be empty.")

            else:

                record = (
                    surname.strip(),
                    int(credit_score),
                    geography,
                    gender,
                    int(age),
                    int(tenure),
                    float(balance),
                    int(products),
                    int(credit_card),
                    int(active),
                    float(salary),
                    int(exited)
                )

                update_customer(edit_id, record)

                st.session_state["customer_message"] = (
                    "Customer updated successfully!"
                )

                st.rerun()


if "customer_message" in st.session_state:

    st.success(
        st.session_state.pop("customer_message")
    )

st.divider()
st.caption("BankConnect CRM | Academic Demonstration Project")

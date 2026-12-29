
from styles import apply_custom_styles
import streamlit as st
import pandas as pd

from datetime import date, timedelta

from database import (
    initialize_database,
    get_customers,
    add_interaction,
    update_interaction_status,
    get_interactions_with_customers
)

st.set_page_config(
    page_title="Customer Follow-ups",
    page_icon="📅",
    layout="wide"
)
apply_custom_styles()

initialize_database()

customers = get_customers()
interactions = get_interactions_with_customers()

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

st.title("📅 Customer Interactions & Follow-ups")

st.caption(
    "Manage customer communication, "
    "relationship activities and follow-up schedules"
)

if "interaction_message" in st.session_state:

    st.success(
        st.session_state.pop(
            "interaction_message"
        )
    )

today = pd.Timestamp(date.today())

interactions["Due_Date"] = pd.to_datetime(
    interactions["follow_up_date"],
    errors="coerce"
)

pending = interactions[
    interactions["status"] == "Pending"
]

overdue = pending[
    pending["Due_Date"] < today
]

due_today = pending[
    pending["Due_Date"] == today
]

upcoming = pending[
    pending["Due_Date"] > today
]

completed = interactions[
    interactions["status"] == "Completed"
]

# =========================
# KPI CARDS
# =========================

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Total Interactions",
    len(interactions)
)

c2.metric(
    "Due Today",
    len(due_today)
)

c3.metric(
    "Upcoming",
    len(upcoming)
)

c4.metric(
    "Overdue",
    len(overdue)
)

c5.metric(
    "Completed",
    len(completed)
)

st.divider()

tab1, tab2, tab3, tab4 = st.tabs([
    "Follow-up Dashboard",
    "Log Interaction",
    "Update Follow-up",
    "Customer History"
])

# =========================
# FOLLOW-UP DASHBOARD
# =========================

with tab1:

    st.subheader("Overdue Follow-ups")

    if overdue.empty:

        st.success(
            "No overdue follow-ups."
        )

    else:

        st.warning(
            f"{len(overdue)} follow-ups "
            "require attention."
        )

        st.dataframe(
            overdue.drop(columns=["Due_Date"]),
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Today's Follow-ups")

    if due_today.empty:

        st.info(
            "No follow-ups scheduled today."
        )

    else:

        st.dataframe(
            due_today.drop(columns=["Due_Date"]),
            use_container_width=True,
            hide_index=True
        )

    st.subheader("Upcoming Follow-ups")

    if upcoming.empty:

        st.info(
            "No upcoming follow-ups."
        )

    else:

        st.dataframe(
            upcoming.sort_values(
                "Due_Date"
            ).drop(columns=["Due_Date"]),
            use_container_width=True,
            hide_index=True
        )

    st.download_button(
        "Download Pending Follow-ups",
        data=pending.drop(
            columns=["Due_Date"]
        ).to_csv(index=False),
        file_name="followups.csv",
        mime="text/csv"
    )

# =========================
# LOG INTERACTION
# =========================

with tab2:

    st.subheader("Record Customer Interaction")

    names = dict(zip(
        customers["CustomerId"],
        customers["Surname"]
    ))

    with st.form("interaction_form"):

        customer_id = st.selectbox(
            "Select Customer",
            customers["CustomerId"].tolist(),
            format_func=lambda x:
                f"{x} - {names[x]}"
        )

        interaction_type = st.selectbox(
            "Interaction Type",
            [
                "Phone Call",
                "Email",
                "Branch Visit",
                "Customer Meeting",
                "Product Discussion",
                "Complaint Resolution",
                "Retention Discussion"
            ]
        )

        notes = st.text_area(
            "Interaction Notes",
            placeholder=(
                "Record customer requirements, "
                "feedback and discussion outcomes"
            )
        )

        needs_followup = st.checkbox(
            "Schedule Follow-up",
            value=True
        )

        follow_up_date = st.date_input(
            "Follow-up Date",
            value=date.today() + timedelta(days=3),
            min_value=date.today()
        )

        submitted = st.form_submit_button(
            "Save Interaction",
            type="primary"
        )

        if submitted:

            if not notes.strip():

                st.error(
                    "Please enter interaction notes."
                )

            else:

                add_interaction(
                    customer_id,
                    interaction_type,
                    notes.strip(),
                    (
                        str(follow_up_date)
                        if needs_followup else None
                    ),
                    (
                        "Pending"
                        if needs_followup
                        else "Completed"
                    )
                )

                st.session_state[
                    "interaction_message"
                ] = "Interaction saved successfully!"

                st.rerun()

# =========================
# UPDATE FOLLOW-UP
# =========================

with tab3:

    st.subheader("Update Follow-up Status")

    if interactions.empty:

        st.info(
            "No interactions available."
        )

    else:

        interaction_id = st.selectbox(
            "Select Interaction ID",
            interactions[
                "interaction_id"
            ].tolist()
        )

        selected = interactions[
            interactions["interaction_id"]
            == interaction_id
        ].iloc[0]

        st.write(
            "**Customer:**",
            selected["Surname"]
        )

        st.write(
            "**Interaction:**",
            selected["interaction_type"]
        )

        st.write(
            "**Notes:**",
            selected["notes"]
        )

        st.write(
            "**Follow-up Date:**",
            selected["follow_up_date"]
        )

        statuses = [
            "Pending",
            "Completed",
            "Cancelled"
        ]

        status = st.selectbox(
            "Update Status",
            statuses,
            index=statuses.index(
                selected["status"]
            )
        )

        if st.button(
            "Save Status",
            type="primary"
        ):

            if (
                status == "Pending"
                and pd.isna(selected["Due_Date"])
            ):

                st.error(
                    "Cannot reopen an interaction "
                    "without a follow-up date. "
                    "Create a new follow-up instead."
                )

            else:

                update_interaction_status(
                    interaction_id,
                    status
                )

                st.session_state[
                    "interaction_message"
                ] = "Follow-up status updated!"

                st.rerun()

# =========================
# CUSTOMER HISTORY
# =========================

with tab4:

    st.subheader("Customer Interaction History")

    customer_id = st.selectbox(
        "Select Customer ID",
        customers["CustomerId"].tolist(),
        key="history_customer"
    )

    history = interactions[
        interactions["customer_id"]
        == customer_id
    ]

    if history.empty:

        st.info(
            "No interactions recorded "
            "for this customer."
        )

    else:

        st.metric(
            "Total Customer Interactions",
            len(history)
        )

        for _, row in history.iterrows():

            with st.container(border=True):

                st.markdown(
                    f"### {row['interaction_type']}"
                )

                st.caption(
                    f"Recorded: {row['created_at']}"
                )

                st.write(row["notes"])

                st.write(
                    "**Follow-up:**",
                    row["follow_up_date"]
                    or "Not scheduled"
                )

                st.write(
                    "**Status:**",
                    row["status"]
                )

st.divider()

st.caption(
    "BankConnect CRM | Academic Demonstration Project"
)

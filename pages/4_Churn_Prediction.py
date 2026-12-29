
from styles import apply_custom_styles
import streamlit as st
import pandas as pd
import numpy as np
import joblib
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path

from database import (
    initialize_database,
    get_customers
)

st.set_page_config(
    page_title="Churn Prediction",
    page_icon="🤖",
    layout="wide"
)
apply_custom_styles()

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"

initialize_database()

df = get_customers()

st.sidebar.title("🏦 BankConnect")
st.sidebar.success("Database Connected")

st.title("🤖 Customer Churn Prediction")

st.caption(
    "Machine learning-powered customer "
    "retention intelligence"
)

# =========================
# LOAD TRAINED MODEL
# =========================

@st.cache_resource
def load_model():

    model = joblib.load(
        MODEL_DIR / "churn_model.pkl"
    )

    features = joblib.load(
        MODEL_DIR / "features.pkl"
    )

    name = joblib.load(
        MODEL_DIR / "model_name.pkl"
    )

    return model, features, name


try:

    model, features, model_name = load_model()

except FileNotFoundError:

    st.error(
        "Trained model not found. "
        "Run python train_model.py first."
    )

    st.stop()

st.sidebar.success("ML Model Loaded")
st.sidebar.caption(model_name)

# =========================
# MODEL PERFORMANCE
# =========================

performance = pd.read_csv(
    MODEL_DIR / "model_performance.csv"
)

best = performance[
    performance["Model"] == model_name
].iloc[0]

c1, c2, c3, c4, c5 = st.columns(5)

c1.metric(
    "Accuracy",
    f"{best['Accuracy']:.2%}"
)

c2.metric(
    "Precision",
    f"{best['Precision']:.2%}"
)

c3.metric(
    "Recall",
    f"{best['Recall']:.2%}"
)

c4.metric(
    "F1 Score",
    f"{best['F1_Score']:.3f}"
)

c5.metric(
    "ROC-AUC",
    f"{best['ROC_AUC']:.3f}"
)

st.caption(
    "Performance measured on the held-out test set."
)

st.divider()

# =========================
# PREDICT CUSTOMER RISK
# =========================

# Exclude customers who already churned
retained = df[df["Exited"] == 0].copy()

# Score only categories represented during training
encoder = (
    model.named_steps["preprocessor"]
    .named_transformers_["cat"]
)

known_geographies = encoder.categories_[0]

supported = retained[
    retained["Geography"].isin(known_geographies)
].copy()

unsupported_count = len(retained) - len(supported)

if unsupported_count:

    st.info(
        f"{unsupported_count} customers have "
        "geographies outside the training dataset "
        "and are excluded from risk scoring."
    )

if supported.empty:

    st.warning("No supported customers to score.")
    st.stop()

supported["Churn_Score"] = model.predict_proba(
    supported[features]
)[:, 1]

supported["Risk_Level"] = np.select(
    [
        supported["Churn_Score"] >= 0.70,
        supported["Churn_Score"] >= 0.40
    ],
    [
        "High Risk",
        "Medium Risk"
    ],
    default="Low Risk"
)

# =========================
# RISK SUMMARY
# =========================

st.subheader("Customer Retention Risk")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Customers Analyzed",
    f"{len(supported):,}"
)

c2.metric(
    "High Risk",
    f"{(supported['Risk_Level'] == 'High Risk').sum():,}"
)

c3.metric(
    "Medium Risk",
    f"{(supported['Risk_Level'] == 'Medium Risk').sum():,}"
)

c4.metric(
    "Low Risk",
    f"{(supported['Risk_Level'] == 'Low Risk').sum():,}"
)

risk_counts = (
    supported["Risk_Level"]
    .value_counts()
    .reset_index()
)

risk_counts.columns = [
    "Risk Level",
    "Customers"
]

col1, col2 = st.columns(2)

with col1:

    fig = px.pie(
        risk_counts,
        names="Risk Level",
        values="Customers",
        hole=0.60,
        title="Customer Risk Distribution",
        color="Risk Level",
        color_discrete_map={
            "High Risk": "#DC2626",
            "Medium Risk": "#F59E0B",
            "Low Risk": "#258778"
        }
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col2:

    fig = px.histogram(
        supported,
        x="Churn_Score",
        nbins=25,
        title="Churn Score Distribution",
        color_discrete_sequence=["#42638a"]
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

st.divider()

# =========================
# INDIVIDUAL PREDICTION
# =========================

st.subheader("Individual Customer Risk Assessment")

customer_id = st.selectbox(
    "Select Customer ID",
    supported["CustomerId"].tolist()
)

customer = supported[
    supported["CustomerId"] == customer_id
].iloc[0]

score = float(customer["Churn_Score"])

risk = customer["Risk_Level"]

left, right = st.columns(2)

with left:

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score * 100,
            number={"suffix": "%"},
            title={"text": "Model Churn Score"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#172B42"},
                "steps": [
                    {
                        "range": [0, 40],
                        "color": "#A7E0CF"
                    },
                    {
                        "range": [40, 70],
                        "color": "#FDE68A"
                    },
                    {
                        "range": [70, 100],
                        "color": "#FCA5A5"
                    }
                ]
            }
        )
    )

    fig.update_layout(height=320)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with right:

    st.subheader(customer["Surname"])

    st.write(
        "**Customer ID:**",
        int(customer["CustomerId"])
    )

    st.write(
        "**Account Balance:**",
        f"{customer['Balance']:,.2f}"
    )

    st.write(
        "**Relationship Tenure:**",
        f"{customer['Tenure']} years"
    )

    st.write(
        "**Banking Products:**",
        int(customer["NumOfProducts"])
    )

    if risk == "High Risk":

        st.error("High Churn Risk")

        st.write(
            "Recommended action: Prioritize "
            "customer feedback and service review."
        )

    elif risk == "Medium Risk":

        st.warning("Medium Churn Risk")

        st.write(
            "Recommended action: Schedule "
            "a relationship follow-up."
        )

    else:

        st.success("Low Churn Risk")

        st.write(
            "Recommended action: Maintain "
            "regular customer engagement."
        )

st.divider()

# =========================
# RETENTION PRIORITY LIST
# =========================

st.subheader("Customer Retention Priority List")

risk_filter = st.selectbox(
    "Filter Risk Level",
    [
        "All",
        "High Risk",
        "Medium Risk",
        "Low Risk"
    ]
)

filtered = supported.copy()

if risk_filter != "All":

    filtered = filtered[
        filtered["Risk_Level"] == risk_filter
    ]

filtered = filtered.sort_values(
    "Churn_Score",
    ascending=False
)

display = filtered[[
    "CustomerId",
    "Surname",
    "Geography",
    "Balance",
    "Tenure",
    "NumOfProducts",
    "Churn_Score",
    "Risk_Level"
]].copy()

display["Churn_Score"] = (
    display["Churn_Score"] * 100
).round(2)

st.dataframe(
    display,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Churn_Score": st.column_config.ProgressColumn(
            "Churn Score (%)",
            min_value=0,
            max_value=100,
            format="%.2f"
        )
    }
)

st.download_button(
    "Download Retention Priority Report",
    data=display.to_csv(index=False),
    file_name="retention_priority.csv",
    mime="text/csv"
)

st.divider()

# =========================
# MODEL COMPARISON
# =========================

st.subheader("Machine Learning Model Comparison")

st.write("Selected model:", model_name)

st.dataframe(
    performance.round(4),
    use_container_width=True,
    hide_index=True
)

comparison = performance.melt(
    id_vars=["Model"],
    value_vars=[
        "Accuracy",
        "Precision",
        "Recall",
        "F1_Score",
        "ROC_AUC"
    ],
    var_name="Metric",
    value_name="Score"
)

fig = px.bar(
    comparison,
    x="Metric",
    y="Score",
    color="Model",
    barmode="group",
    text_auto=".2f"
)

fig.update_yaxes(range=[0, 1])

st.plotly_chart(
    fig,
    use_container_width=True
)

# =========================
# CONFUSION MATRIX
# =========================

st.subheader("Confusion Matrix")

cm = pd.read_csv(
    MODEL_DIR / "confusion_matrix.csv",
    index_col=0
)

fig = px.imshow(
    cm,
    text_auto=True,
    color_continuous_scale="Blues",
    aspect="auto"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

st.warning(
    "Academic demonstration only. Model scores "
    "are not calibrated future churn probabilities. "
    "Risk thresholds are illustrative and should "
    "not be used for actual banking decisions."
)

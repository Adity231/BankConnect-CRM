
import streamlit as st


def apply_custom_styles():

    st.markdown("""
    <style>

    .stApp {
        background-color: #F8FAFC;
    }

    [data-testid="stSidebar"] {
        background-color: #EDF2F7;
        border-right: 1px solid #E2E8F0;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 3px 8px rgba(0,0,0,0.04);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B;
        font-weight: 500;
    }

    [data-testid="stMetricValue"] {
        color: #172B42;
        font-weight: 700;
    }

    h1 {
        color: #172B42;
        font-weight: 750;
    }

    h2, h3 {
        color: #243B53;
    }

    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 42px;
    }

    [data-testid="stDataFrame"] {
        border-radius: 10px;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    </style>
    """, unsafe_allow_html=True)



def dashboard_banner():

    st.markdown(
        """
<div style="background: linear-gradient(110deg, #172B42, #345675); padding: 30px; border-radius: 14px; margin-bottom: 25px; color: white;">
<div style="font-size: 13px; letter-spacing: 2px; color: #CBD5E1;">BANKCONNECT CRM</div>
<div style="font-size: 30px; font-weight: 700; margin-top: 8px;">Relationship Manager Dashboard</div>
<div style="font-size: 15px; color: #E2E8F0; margin-top: 10px;">Customer Intelligence | Sales Performance | Retention Analytics</div>
</div>
        """,
        unsafe_allow_html=True
    )



import pandas as pd
import numpy as np


# Customer segmentation
def segment_customers(df):

    df = df.copy()

    conditions = [
        df["Exited"] == 1,

        df["IsActiveMember"] == 0,

        df["Tenure"] <= 1,

        df["Balance"] >= 100000,

        df["Balance"] >= 50000
    ]

    segments = [
        "Churned",
        "Inactive",
        "New Customer",
        "High Value",
        "Growth Potential"
    ]

    df["Segment"] = np.select(
        conditions,
        segments,
        default="Regular"
    )

    return df


# Generate cross-selling opportunities
def generate_recommendations(df):

    recommendations = []

    for _, customer in df.iterrows():

        # Exclude customers who already left
        if customer["Exited"] == 1:
            continue

        customer_id = int(customer["CustomerId"])
        surname = customer["Surname"]

        def add_opportunity(product, reason, priority):

            recommendations.append({
                "CustomerId": customer_id,
                "Surname": surname,
                "Product": product,
                "Reason": reason,
                "Priority": priority
            })

        # Inactive customers
        if customer["IsActiveMember"] == 0:

            add_opportunity(
                "Reactivation Campaign",
                "Customer is currently inactive",
                "High"
            )

            continue

        # Credit card opportunity
        if customer["HasCrCard"] == 0:

            add_opportunity(
                "Credit Card",
                "Customer does not hold a credit card",
                "Medium"
            )

        # Fixed deposit opportunity
        if customer["Balance"] >= 100000:

            add_opportunity(
                "Fixed Deposit",
                "High account balance",
                "High"
            )

        # Personal loan enquiry
        if customer["NumOfProducts"] == 1:

            add_opportunity(
                "Personal Loan Enquiry",
                "Active single-product customer",
                "Medium"
            )

        # Investment services
        if customer["Balance"] >= 150000:

            add_opportunity(
                "Investment Services",
                "High portfolio balance",
                "High"
            )

        # Additional product opportunity
        if customer["NumOfProducts"] == 1:

            add_opportunity(
                "Additional Banking Products",
                "Opportunity to expand relationship",
                "Medium"
            )

    return pd.DataFrame(
        recommendations,
        columns=[
            "CustomerId",
            "Surname",
            "Product",
            "Reason",
            "Priority"
        ]
    )

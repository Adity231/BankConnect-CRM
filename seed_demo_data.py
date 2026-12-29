
import random
from datetime import date, timedelta

from database import (
    initialize_database,
    get_connection,
    get_customers
)


def seed_demo_data():

    random.seed(42)

    initialize_database()

    customers = get_customers()

    retained = customers[
        customers["Exited"] == 0
    ]

    customer_ids = retained["CustomerId"].tolist()

    products = [
        "Credit Card",
        "Fixed Deposit",
        "Personal Loan Enquiry",
        "Home Loan Enquiry",
        "Savings Account",
        "Investment Services",
        "Recurring Deposit"
    ]

    statuses = (
        ["New"] * 20
        + ["Contacted"] * 25
        + ["Interested"] * 15
        + ["Converted"] * 30
        + ["Lost"] * 10
    )

    random.shuffle(statuses)

    conn = get_connection()

    try:

        conn.execute("BEGIN IMMEDIATE")

        existing = conn.execute("""
            SELECT COUNT(*)
            FROM leads
            WHERE notes LIKE '[DEMO]%'
        """).fetchone()[0]

        existing_interactions = conn.execute("""
            SELECT COUNT(*)
            FROM interactions
            WHERE notes LIKE '[DEMO]%'
        """).fetchone()[0]

        if existing or existing_interactions:

            print("Demo data already exists.")
            return

        selected_customers = random.sample(
            customer_ids, 100
        )

        # Generate 100 sales leads

        for customer_id, status in zip(
            selected_customers, statuses
        ):

            product = random.choice(products)

            conn.execute("""
                INSERT INTO leads (
                    customer_id,
                    product,
                    status,
                    priority,
                    notes
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                int(customer_id),
                product,
                status,
                random.choice([
                    "High", "Medium", "Low"
                ]),
                f"[DEMO] Discussion regarding {product}"
            ))

        # Generate 60 customer interactions

        interaction_types = [
            "Phone Call",
            "Email",
            "Branch Visit",
            "Customer Meeting",
            "Product Discussion",
            "Retention Discussion"
        ]

        for i in range(60):

            customer_id = random.choice(
                selected_customers
            )

            followup = date.today() + timedelta(
                days=random.randint(-7, 14)
            )

            status = random.choice([
                "Pending",
                "Pending",
                "Completed"
            ])

            conn.execute("""
                INSERT INTO interactions (
                    customer_id,
                    interaction_type,
                    notes,
                    follow_up_date,
                    status
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                int(customer_id),
                random.choice(interaction_types),
                "[DEMO] Customer relationship follow-up",
                str(followup),
                status
            ))

        conn.commit()

        print("100 demo sales leads created.")
        print("60 demo interactions created.")
        print("Demo data generated successfully.")

    finally:

        conn.close()


if __name__ == "__main__":

    seed_demo_data()

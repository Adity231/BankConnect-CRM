
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "bankconnect.db"
CSV_PATH = BASE_DIR / "data" / "Churn_Modelling.csv"


# Database connection
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Initialize database
def initialize_database():

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = get_connection()
    cursor = conn.cursor()

    # Customers table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            CustomerId INTEGER PRIMARY KEY,
            Surname TEXT NOT NULL,
            CreditScore INTEGER,
            Geography TEXT,
            Gender TEXT,
            Age INTEGER,
            Tenure INTEGER,
            Balance REAL,
            NumOfProducts INTEGER,
            HasCrCard INTEGER,
            IsActiveMember INTEGER,
            EstimatedSalary REAL,
            Exited INTEGER DEFAULT 0
        )
    """)

    # Sales leads table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            lead_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            product TEXT NOT NULL,
            status TEXT DEFAULT 'New',
            priority TEXT DEFAULT 'Medium',
            notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id)
                REFERENCES customers(CustomerId)
        )
    """)

    # Customer interactions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS interactions (
            interaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL,
            interaction_type TEXT,
            notes TEXT,
            follow_up_date TEXT,
            status TEXT DEFAULT 'Pending',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (customer_id)
                REFERENCES customers(CustomerId)
        )
    """)

    conn.commit()

    # Import CSV only if customers table is empty
    cursor.execute("SELECT COUNT(*) FROM customers")
    count = cursor.fetchone()[0]

    if count == 0:

        df = pd.read_csv(CSV_PATH)

        df = df.drop(
            columns=["RowNumber"],
            errors="ignore"
        )

        df.to_sql(
            "customers",
            conn,
            if_exists="append",
            index=False
        )

        print(f"{len(df)} customers imported successfully.")

    else:
        print(f"Database already contains {count} customers.")

    conn.close()


# Retrieve all customers
def get_customers():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM customers",
        conn
    )

    conn.close()

    return df


# Retrieve all sales leads
def get_leads():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM leads",
        conn
    )

    conn.close()

    return df


# Retrieve all interactions
def get_interactions():

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM interactions",
        conn
    )

    conn.close()

    return df


# Retrieve individual customer
def get_customer(customer_id):

    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM customers WHERE CustomerId = ?",
        conn,
        params=(int(customer_id),)
    )

    conn.close()

    return df


# Add new customer
def add_customer(customer):

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO customers (
                CustomerId, Surname, CreditScore,
                Geography, Gender, Age, Tenure,
                Balance, NumOfProducts, HasCrCard,
                IsActiveMember, EstimatedSalary, Exited
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, customer)

        conn.commit()

    finally:
        conn.close()


# Update existing customer
def update_customer(customer_id, customer):

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE customers
            SET Surname = ?,
                CreditScore = ?,
                Geography = ?,
                Gender = ?,
                Age = ?,
                Tenure = ?,
                Balance = ?,
                NumOfProducts = ?,
                HasCrCard = ?,
                IsActiveMember = ?,
                EstimatedSalary = ?,
                Exited = ?
            WHERE CustomerId = ?
        """, (*customer, int(customer_id)))

        conn.commit()

    finally:
        conn.close()



# =========================
# SALES LEAD MANAGEMENT
# =========================

def add_lead(customer_id, product, priority, notes):

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO leads (
                customer_id,
                product,
                priority,
                notes
            )
            VALUES (?, ?, ?, ?)
        """, (
            int(customer_id),
            product,
            priority,
            notes
        ))

        conn.commit()

    finally:
        conn.close()


def update_lead(lead_id, status, priority, notes):

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE leads
            SET status = ?,
                priority = ?,
                notes = ?
            WHERE lead_id = ?
        """, (
            status,
            priority,
            notes,
            int(lead_id)
        ))

        conn.commit()

    finally:
        conn.close()


def get_leads_with_customers():

    conn = get_connection()

    try:
        return pd.read_sql_query("""
            SELECT
                l.lead_id,
                l.customer_id,
                c.Surname,
                l.product,
                l.status,
                l.priority,
                l.notes,
                l.created_at
            FROM leads l
            JOIN customers c
                ON l.customer_id = c.CustomerId
            ORDER BY l.created_at DESC
        """, conn)

    finally:
        conn.close()


# =========================
# CUSTOMER INTERACTIONS
# =========================

def add_interaction(
    customer_id,
    interaction_type,
    notes,
    follow_up_date,
    status="Pending"
):

    conn = get_connection()

    try:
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
            interaction_type,
            notes,
            follow_up_date,
            status
        ))

        conn.commit()

    finally:
        conn.close()


def update_interaction_status(
    interaction_id,
    status
):

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE interactions
            SET status = ?
            WHERE interaction_id = ?
        """, (
            status,
            int(interaction_id)
        ))

        conn.commit()

    finally:
        conn.close()


def get_interactions_with_customers():

    conn = get_connection()

    try:
        return pd.read_sql_query("""
            SELECT
                i.interaction_id,
                i.customer_id,
                c.Surname,
                i.interaction_type,
                i.notes,
                i.follow_up_date,
                i.status,
                i.created_at
            FROM interactions i
            JOIN customers c
                ON i.customer_id = c.CustomerId
            ORDER BY i.created_at DESC
        """, conn)

    finally:
        conn.close()


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")
    print("Total customers:", len(get_customers()))
    print("Total leads:", len(get_leads()))
    print("Total interactions:", len(get_interactions()))

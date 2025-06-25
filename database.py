import sqlite3
from pathlib import Path

import pandas as pd

# --- DATABASE SETUP ---
DB_FILE = Path(__file__).resolve().parent / "data" / "transactions.db"
DB_FILE.parent.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    """Creates a database connection."""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initializes the database and creates the transactions table if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT,
            subcategory TEXT,
            card TEXT,
            statement_name TEXT
        )
    """
    )
    conn.commit()
    conn.close()


def add_transaction(date, description, amount, card, statement_name, category=None, subcategory=None):
    """Adds a single transaction to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO transactions (date, description, amount, card, statement_name, category, subcategory)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """,
        (date, description, amount, card, statement_name, category, subcategory),
    )
    conn.commit()
    conn.close()


def add_transactions_from_df(df):
    """Adds multiple transactions from a DataFrame to the database."""
    conn = get_db_connection()
    df.to_sql("transactions", conn, if_exists="append", index=False)
    conn.close()


def get_all_transactions():
    """Fetches all transactions from the database."""
    conn = get_db_connection()
    df = pd.read_sql_query("SELECT * FROM transactions", conn)
    conn.close()
    return df


import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "finance.db"


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL,
                amount INTEGER NOT NULL CHECK(amount > 0),
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT
            )
        """)


def add_transaction(kind, amount, category, date, description):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO transactions
            (type, amount, category, date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (kind, amount, category, date, description))


def get_transactions():
    with sqlite3.connect(DB_PATH) as conn:
        return conn.execute("""
            SELECT * FROM transactions ORDER BY date DESC, id DESC
        """).fetchall()


def delete_transaction(transaction_id):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "DELETE FROM transactions WHERE id = ?",
            (transaction_id,)
        )


def update_transaction(transaction_id, kind, amount,
                       category, date, description):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            UPDATE transactions
            SET type = ?, amount = ?, category = ?,
                date = ?, description = ?
            WHERE id = ?
        """, (kind, amount, category, date,
              description, transaction_id))

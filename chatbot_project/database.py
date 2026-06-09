import sqlite3
from datetime import datetime
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "chatbot.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_connection() as conn:
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                status TEXT NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                timestamp DATETIME NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS escalations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                timestamp DATETIME NOT NULL
            )
            """
        )

        cursor.executemany(
            """
            INSERT OR IGNORE INTO orders (order_id, status)
            VALUES (?, ?)
            """,
            [
                ("ORD12345", "Processing"),
                ("ORD23456", "Shipped"),
                ("ORD34567", "Delivered"),
            ],
        )

        conn.commit()


def get_order_status(order_id):
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT status FROM orders WHERE UPPER(order_id) = UPPER(?)",
            (order_id,),
        )
        result = cursor.fetchone()
        return result[0] if result else None


def insert_complaint(user_message):
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO complaints (user_message, timestamp)
            VALUES (?, ?)
            """,
            (user_message, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()


def insert_escalation(user_message):
    init_db()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO escalations (user_message, timestamp)
            VALUES (?, ?)
            """,
            (user_message, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
        conn.commit()

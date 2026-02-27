import sqlite3
from contextlib import contextmanager
from config import DB_PATH


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                vendor_hint TEXT,
                raw_text TEXT NOT NULL,
                extracted_data TEXT NOT NULL,
                confidence_scores TEXT NOT NULL,
                is_duplicate INTEGER DEFAULT 0,
                is_anomaly INTEGER DEFAULT 0,
                risk_score INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                layout_signature TEXT NOT NULL,
                field_positions TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(vendor_name, layout_signature)
            )
            """
        )
        conn.commit()


@contextmanager
def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

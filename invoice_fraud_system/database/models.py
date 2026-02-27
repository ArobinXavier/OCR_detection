import json
from typing import Any, Dict, List, Optional

from database.db import get_db_connection


def insert_invoice(record: Dict[str, Any]) -> int:
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO invoices
                (file_name, vendor_hint, raw_text, extracted_data, confidence_scores,
                 is_duplicate, is_anomaly, risk_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["file_name"],
                record.get("vendor_hint"),
                record["raw_text"],
                json.dumps(record["extracted_data"]),
                json.dumps(record["confidence_scores"]),
                int(record.get("is_duplicate", False)),
                int(record.get("is_anomaly", False)),
                int(record.get("risk_score", 0)),
            ),
        )
        conn.commit()
        return cursor.lastrowid


def get_invoices() -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        rows = conn.execute("SELECT * FROM invoices ORDER BY created_at DESC").fetchall()
    data = []
    for row in rows:
        invoice = dict(row)
        invoice["extracted_data"] = json.loads(invoice["extracted_data"])
        invoice["confidence_scores"] = json.loads(invoice["confidence_scores"])
        data.append(invoice)
    return data


def get_invoices_by_vendor(vendor_name: str) -> List[Dict[str, Any]]:
    with get_db_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM invoices WHERE vendor_hint = ? ORDER BY created_at", (vendor_name,)
        ).fetchall()
    parsed = []
    for row in rows:
        item = dict(row)
        item["extracted_data"] = json.loads(item["extracted_data"])
        parsed.append(item)
    return parsed


def save_template(vendor_name: str, layout_signature: str, field_positions: Dict[str, Any]) -> None:
    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO templates (vendor_name, layout_signature, field_positions)
            VALUES (?, ?, ?)
            """,
            (vendor_name, layout_signature, json.dumps(field_positions)),
        )
        conn.commit()


def get_template(vendor_name: Optional[str], layout_signature: str) -> Optional[Dict[str, Any]]:
    with get_db_connection() as conn:
        if vendor_name:
            row = conn.execute(
                """
                SELECT * FROM templates
                WHERE layout_signature = ? AND vendor_name = ?
                """,
                (layout_signature, vendor_name),
            ).fetchone()
            if row:
                template = dict(row)
                template["field_positions"] = json.loads(template["field_positions"])
                return template

        row = conn.execute(
            "SELECT * FROM templates WHERE layout_signature = ?", (layout_signature,)
        ).fetchone()

    if not row:
        return None
    template = dict(row)
    template["field_positions"] = json.loads(template["field_positions"])
    return template

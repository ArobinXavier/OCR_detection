from collections import defaultdict
from datetime import datetime
from typing import Any, Dict

import pandas as pd

from database.models import get_invoices


class ReportGenerator:
    def build_dashboard_payload(self) -> Dict[str, Any]:
        invoices = get_invoices()
        if not invoices:
            return {
                "invoice_count": 0,
                "vendor_totals": {},
                "monthly_totals": {},
                "high_risk": [],
                "confidence_heatmap": {},
                "dynamic_keys": [],
                "invoices": [],
            }

        vendor_totals = defaultdict(float)
        monthly_totals = defaultdict(float)
        confidence_heatmap = defaultdict(list)
        dynamic_keys = set()

        for inv in invoices:
            extracted = inv["extracted_data"]
            confidence = inv["confidence_scores"]
            vendor = extracted.get("vendor_name", "Unknown")
            amount = self._to_float(extracted.get("total_amount"))
            vendor_totals[vendor] += amount
            created_month = datetime.fromisoformat(inv["created_at"]).strftime("%Y-%m")
            monthly_totals[created_month] += amount
            for k, v in confidence.items():
                confidence_heatmap[k].append(v)
            dynamic_keys.update(extracted.keys())

        averaged_heatmap = {k: round(float(pd.Series(v).mean()), 3) for k, v in confidence_heatmap.items()}
        high_risk = [inv for inv in invoices if inv["risk_score"] >= 60]

        return {
            "invoice_count": len(invoices),
            "vendor_totals": dict(sorted(vendor_totals.items(), key=lambda x: x[1], reverse=True)),
            "monthly_totals": dict(sorted(monthly_totals.items())),
            "high_risk": high_risk,
            "confidence_heatmap": averaged_heatmap,
            "dynamic_keys": sorted(dynamic_keys),
            "invoices": invoices,
        }

    @staticmethod
    def _to_float(value: Any) -> float:
        try:
            return float(str(value).replace(",", "").replace("₹", ""))
        except (TypeError, ValueError):
            return 0.0

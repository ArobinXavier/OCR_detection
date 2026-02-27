from collections import Counter
from typing import Dict

from database.models import get_invoices


class RiskScorer:
    def score(self, extracted_data: Dict, confidence_scores: Dict, duplicate: bool, anomaly: bool) -> int:
        total = 0
        if duplicate:
            total += 30
        if anomaly:
            total += 25
        if not extracted_data.get("tax_id"):
            total += 15
        if any(score < 0.6 for score in confidence_scores.values()):
            total += 10

        vendors = [inv["vendor_hint"] for inv in get_invoices() if inv.get("vendor_hint")]
        vendor_counts = Counter(vendors)
        vendor_name = extracted_data.get("vendor_name")
        if vendor_name and vendor_counts.get(vendor_name, 0) >= 5:
            total += 20

        return min(total, 100)

from typing import Dict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from database.models import get_invoices


class DuplicateChecker:
    def is_duplicate(self, extracted_data: Dict, raw_text: str) -> bool:
        invoices = get_invoices()
        if not invoices:
            return False

        invoice_number = extracted_data.get("invoice_number", "").strip().lower()
        vendor = extracted_data.get("vendor_name", "").strip().lower()

        for inv in invoices:
            existing = inv["extracted_data"]
            if invoice_number and vendor:
                if (
                    existing.get("invoice_number", "").strip().lower() == invoice_number
                    and existing.get("vendor_name", "").strip().lower() == vendor
                ):
                    return True

        corpus = [inv["raw_text"] for inv in invoices] + [raw_text]
        matrix = TfidfVectorizer(stop_words="english").fit_transform(corpus)
        score = cosine_similarity(matrix[-1], matrix[:-1]).max()
        return score > 0.95

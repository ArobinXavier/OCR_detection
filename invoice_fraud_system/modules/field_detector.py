import re
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


@dataclass
class FieldMatch:
    value: str
    confidence: float
    source: str


class UniversalFieldDetector:
    SYNONYMS = {
        "invoice_number": ["invoice no", "invoice number", "inv #", "bill no", "ref no", "invoice#"],
        "vendor_name": ["vendor", "supplier", "from", "company", "seller", "billed by"],
        "invoice_date": ["date", "invoice date", "bill date", "issued on"],
        "tax_id": ["gst", "gstin", "tax id", "registration no", "vat", "tin"],
        "total_amount": ["total", "grand total", "amount payable", "net amount", "balance due", "invoice total"],
        "subtotal": ["subtotal", "taxable amount", "amount before tax"],
        "currency": ["currency", "curr", "fx"],
    }

    REGEX_PATTERNS = {
        "invoice_number": re.compile(r"\b(?:[A-Z]{1,4}-?)?\d{3,}[A-Z0-9/-]*\b", re.IGNORECASE),
        "invoice_date": re.compile(r"\b(?:\d{2}[/-]\d{2}[/-]\d{2,4}|\d{4}[/-]\d{2}[/-]\d{2}|\d{1,2}\s+[A-Za-z]{3,9}\s+\d{2,4})\b"),
        "tax_id": re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]\d[Z][A-Z0-9]\b"),
        "currency": re.compile(r"(?:₹|\$|€|INR|USD|EUR)", re.IGNORECASE),
        "amount": re.compile(r"(?<!\w)(?:₹|\$|€|INR|USD|EUR)?\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?(?!\w)", re.IGNORECASE),
    }

    def detect(self, text: str) -> Tuple[Dict[str, str], Dict[str, float], Dict[str, str]]:
        extracted: Dict[str, str] = {}
        confidence: Dict[str, float] = {}
        source: Dict[str, str] = {}

        lines = [line.strip() for line in text.splitlines() if line.strip()]

        for logical_field in self.SYNONYMS:
            match = self._keyword_based_lookup(lines, logical_field)
            if match:
                extracted[logical_field], confidence[logical_field], source[logical_field] = (
                    match.value,
                    match.confidence,
                    match.source,
                )

        regex_results = self._regex_scan(text)
        for key, match in regex_results.items():
            if key not in extracted or confidence.get(key, 0) < match.confidence:
                extracted[key], confidence[key], source[key] = match.value, match.confidence, match.source

        if "total_amount" not in extracted:
            amount_match = self._heuristic_amount(lines, text)
            if amount_match:
                extracted["total_amount"] = amount_match.value
                confidence["total_amount"] = amount_match.confidence
                source["total_amount"] = amount_match.source

        return extracted, confidence, source

    def _keyword_based_lookup(self, lines: List[str], logical_field: str) -> Optional[FieldMatch]:
        synonyms = self.SYNONYMS[logical_field]
        for idx, line in enumerate(lines):
            lower_line = line.lower()
            for keyword in synonyms:
                if keyword in lower_line:
                    value = self._value_after_keyword(line, keyword)
                    if not value and idx + 1 < len(lines):
                        value = lines[idx + 1]
                    if value:
                        return FieldMatch(value=value.strip(" :-"), confidence=0.9, source="keyword")
        return None

    @staticmethod
    def _value_after_keyword(line: str, keyword: str) -> str:
        pattern = re.compile(rf"{re.escape(keyword)}\s*[:\-]?\s*(.+)", re.IGNORECASE)
        matched = pattern.search(line)
        return matched.group(1).strip() if matched else ""

    def _regex_scan(self, text: str) -> Dict[str, FieldMatch]:
        candidates: Dict[str, List[str]] = defaultdict(list)
        for field, pattern in self.REGEX_PATTERNS.items():
            found = pattern.findall(text)
            if found:
                candidates[field].extend(found)

        results: Dict[str, FieldMatch] = {}
        if candidates.get("invoice_number"):
            results["invoice_number"] = FieldMatch(candidates["invoice_number"][0], 0.7, "regex")
        if candidates.get("invoice_date"):
            results["invoice_date"] = FieldMatch(candidates["invoice_date"][0], 0.7, "regex")
        if candidates.get("tax_id"):
            results["tax_id"] = FieldMatch(candidates["tax_id"][0], 0.75, "regex")
        if candidates.get("currency"):
            results["currency"] = FieldMatch(candidates["currency"][0], 0.7, "regex")
        if candidates.get("amount"):
            cleaned = [self._to_float(v) for v in candidates["amount"]]
            top = max(cleaned) if cleaned else None
            if top is not None:
                results["total_amount"] = FieldMatch(f"{top:.2f}", 0.6, "regex")
        return results

    def _heuristic_amount(self, lines: List[str], text: str) -> Optional[FieldMatch]:
        ranked = []
        for line in lines:
            low = line.lower()
            nums = self.REGEX_PATTERNS["amount"].findall(line)
            for token in nums:
                val = self._to_float(token)
                weight = 1.0
                if any(tag in low for tag in ["total", "payable", "due", "net"]):
                    weight = 1.8
                ranked.append((val * weight, val))

        if ranked:
            ranked.sort(reverse=True, key=lambda x: x[0])
            return FieldMatch(value=f"{ranked[0][1]:.2f}", confidence=0.5, source="heuristic")

        all_nums = [self._to_float(v) for v in self.REGEX_PATTERNS["amount"].findall(text)]
        if not all_nums:
            return None
        return FieldMatch(value=f"{max(all_nums):.2f}", confidence=0.45, source="heuristic")

    @staticmethod
    def _to_float(token: str) -> float:
        cleaned = re.sub(r"[^\d.]", "", token.replace(",", ""))
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

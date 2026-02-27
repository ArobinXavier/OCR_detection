from typing import Dict, Tuple

from modules.field_detector import UniversalFieldDetector
from modules.template_manager import TemplateManager


class UniversalInvoiceParser:
    def __init__(self):
        self.detector = UniversalFieldDetector()
        self.template_manager = TemplateManager()

    def parse(self, text: str) -> Tuple[Dict, Dict, Dict]:
        extracted, confidence, source = self.detector.detect(text)
        vendor_hint = extracted.get("vendor_name")
        template = self.template_manager.fetch(vendor_hint, text)
        if template:
            for field, value in template["field_positions"].items():
                if field not in extracted:
                    extracted[field] = value
                    confidence[field] = 0.85
                    source[field] = "template"
        return extracted, confidence, source

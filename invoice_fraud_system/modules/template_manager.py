import hashlib
from typing import Dict, Optional

from database.models import get_template, save_template


class TemplateManager:
    @staticmethod
    def build_layout_signature(text: str) -> str:
        normalized = "\n".join([line.strip().lower() for line in text.splitlines() if line.strip()])
        return hashlib.sha256(normalized[:3000].encode("utf-8")).hexdigest()

    def fetch(self, vendor_name: Optional[str], text: str) -> Optional[Dict]:
        signature = self.build_layout_signature(text)
        return get_template(vendor_name, signature)

    def persist(self, vendor_name: str, text: str, field_positions: Dict) -> str:
        signature = self.build_layout_signature(text)
        save_template(vendor_name, signature, field_positions)
        return signature

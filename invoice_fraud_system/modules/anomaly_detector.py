from typing import Dict, List

import numpy as np
from sklearn.ensemble import IsolationForest

from database.models import get_invoices_by_vendor


class AnomalyDetector:
    def is_anomaly(self, extracted_data: Dict) -> bool:
        vendor = extracted_data.get("vendor_name")
        amount = self._to_float(extracted_data.get("total_amount"))
        if not vendor or amount <= 0:
            return False

        history = get_invoices_by_vendor(vendor)
        amounts: List[float] = [self._to_float(i["extracted_data"].get("total_amount")) for i in history]
        amounts = [a for a in amounts if a > 0]
        if len(amounts) < 3:
            return False

        mean = np.mean(amounts)
        std = np.std(amounts) or 1
        z_score = abs((amount - mean) / std)
        if z_score > 2.5:
            return True

        model = IsolationForest(contamination=0.1, random_state=42)
        series = np.array(amounts + [amount]).reshape(-1, 1)
        labels = model.fit_predict(series)
        return labels[-1] == -1

    @staticmethod
    def _to_float(value) -> float:
        if value is None:
            return 0.0
        try:
            return float(str(value).replace(",", "").replace("₹", ""))
        except ValueError:
            return 0.0

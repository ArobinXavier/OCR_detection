import os
from typing import Dict

from flask import Flask, jsonify, render_template, request
from werkzeug.utils import secure_filename

from config import ALLOWED_EXTENSIONS, UPLOAD_FOLDER
from database.db import init_db
from database.models import insert_invoice
from modules.anomaly_detector import AnomalyDetector
from modules.duplicate_checker import DuplicateChecker
from modules.ocr_engine import OCREngine, OCRProcessingError
from modules.report_generator import ReportGenerator
from modules.risk_scoring import RiskScorer
from modules.template_manager import TemplateManager
from modules.universal_parser import UniversalInvoiceParser

app = Flask(__name__)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ocr_engine = OCREngine()
parser = UniversalInvoiceParser()
duplicate_checker = DuplicateChecker()
anomaly_detector = AnomalyDetector()
risk_scorer = RiskScorer()
template_manager = TemplateManager()
report_generator = ReportGenerator()


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/process", methods=["POST"])
def process_invoice():
    if "invoice" not in request.files:
        return jsonify({"error": "No invoice file provided"}), 400

    file = request.files["invoice"]
    if file.filename == "" or not allowed_file(file.filename):
        return jsonify({"error": "Unsupported or missing file"}), 400

    filename = secure_filename(file.filename)
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    file.save(file_path)

    try:
        raw_text = ocr_engine.extract_text(file_path)
    except OCRProcessingError as exc:
        return jsonify({"error": str(exc)}), 422
    except Exception as exc:
        return jsonify({"error": f"Unexpected processing error: {exc}"}), 500

    extracted_data, confidence_scores, sources = parser.parse(raw_text)

    duplicate = duplicate_checker.is_duplicate(extracted_data, raw_text)
    anomaly = anomaly_detector.is_anomaly(extracted_data)
    risk_score = risk_scorer.score(extracted_data, confidence_scores, duplicate, anomaly)

    invoice_id = insert_invoice(
        {
            "file_name": filename,
            "vendor_hint": extracted_data.get("vendor_name"),
            "raw_text": raw_text,
            "extracted_data": extracted_data,
            "confidence_scores": confidence_scores,
            "is_duplicate": duplicate,
            "is_anomaly": anomaly,
            "risk_score": risk_score,
        }
    )

    return jsonify(
        {
            "invoice_id": invoice_id,
            "extracted_data": extracted_data,
            "confidence_scores": confidence_scores,
            "source": sources,
            "flags": {"duplicate": duplicate, "anomaly": anomaly},
            "risk_score": risk_score,
        }
    )


@app.route("/template", methods=["POST"])
def save_template():
    payload: Dict = request.get_json(force=True)
    vendor_name = payload.get("vendor_name")
    raw_text = payload.get("raw_text")
    field_positions = payload.get("field_positions")
    if not vendor_name or not raw_text or not isinstance(field_positions, dict):
        return jsonify({"error": "vendor_name, raw_text and field_positions are required"}), 400

    signature = template_manager.persist(vendor_name, raw_text, field_positions)
    return jsonify({"message": "template_saved", "layout_signature": signature})


@app.route("/dashboard")
def dashboard():
    payload = report_generator.build_dashboard_payload()
    return render_template("dashboard.html", data=payload)


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)

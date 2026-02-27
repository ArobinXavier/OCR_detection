# Universal Invoice Processing System (AI-Powered)

A modular Flask + SQLite backend for processing invoices across variable formats and layouts (structured, semi-structured, multi-page OCR).

## Project structure

```text
invoice_fraud_system/
├── app.py
├── config.py
├── requirements.txt
├── database/
│   ├── db.py
│   └── models.py
├── modules/
│   ├── ocr_engine.py
│   ├── universal_parser.py
│   ├── field_detector.py
│   ├── duplicate_checker.py
│   ├── anomaly_detector.py
│   ├── risk_scoring.py
│   ├── template_manager.py
│   └── report_generator.py
├── sample_invoices/
├── uploads/
├── outputs/
├── templates/
└── static/
```

## Setup

1. Create virtual environment and install dependencies:

```bash
cd invoice_fraud_system
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Install local system dependencies for OCR/PDF:
   - `tesseract-ocr`
   - `poppler-utils`

3. (Optional, recommended for Windows) set explicit binary paths:

```bash
# PowerShell example
$env:TESSERACT_CMD="C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
$env:POPPLER_PATH="C:\\poppler\\Library\\bin"
```

If Poppler or Tesseract is not configured correctly, `/process` now returns a clear JSON error (HTTP 422) instead of a server 500 traceback.

4. Start application:

```bash
python app.py
```

5. Open UI:
   - Upload + process: `http://localhost:5000/`
   - Dashboard: `http://localhost:5000/dashboard`

## API endpoints

- `POST /process` (form-data: `invoice` file)
- `POST /template` (json: `vendor_name`, `raw_text`, `field_positions`)
- `GET /dashboard`
- `GET /health`

## Example test invoices

Use files in `invoice_fraud_system/sample_invoices/` to test parsing behavior quickly.

## Notes

- Extraction is dynamic via synonym matching + regex + heuristics.
- Parsed output is stored as JSON, not rigid invoice columns.
- Risk scoring combines duplicate/anomaly/confidence/tax/vendor-frequency factors.

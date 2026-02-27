import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "outputs")
DB_PATH = os.path.join(BASE_DIR, "database", "invoices.db")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "pdf", "txt"}

# Optional runtime paths (especially useful on Windows)
# - POPPLER_PATH should point to poppler's `bin` directory (for pdf2image)
# - TESSERACT_CMD should point to tesseract executable if not on PATH
POPPLER_PATH = os.getenv("POPPLER_PATH")
TESSERACT_CMD = os.getenv("TESSERACT_CMD")

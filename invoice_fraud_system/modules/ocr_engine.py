import os
from typing import List

import pytesseract
from pdf2image import convert_from_path
from pdf2image.exceptions import PDFInfoNotInstalledError, PDFPageCountError, PDFSyntaxError
from PIL import Image

from config import POPPLER_PATH, TESSERACT_CMD


class OCRProcessingError(RuntimeError):
    """Raised when OCR extraction cannot be completed in current runtime."""


class OCREngine:
    def __init__(self):
        # Allow overriding executable location for environments where PATH is not configured.
        if TESSERACT_CMD:
            pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

    def extract_text(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self._extract_pdf_text(file_path)
        if ext in {".png", ".jpg", ".jpeg"}:
            return self._extract_image_text(file_path)
        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as handle:
                return handle.read()
        raise OCRProcessingError(f"Unsupported file type: {ext}")

    def _extract_image_text(self, image_path: str) -> str:
        try:
            image = Image.open(image_path)
            return pytesseract.image_to_string(image)
        except pytesseract.TesseractNotFoundError as exc:
            raise OCRProcessingError(
                "Tesseract executable not found. Install Tesseract OCR and/or set TESSERACT_CMD environment variable."
            ) from exc

    def _extract_pdf_text(self, pdf_path: str) -> str:
        try:
            kwargs = {"poppler_path": POPPLER_PATH} if POPPLER_PATH else {}
            pages: List[Image.Image] = convert_from_path(pdf_path, **kwargs)
            text_chunks = [pytesseract.image_to_string(page) for page in pages]
            return "\n".join(text_chunks)
        except PDFInfoNotInstalledError as exc:
            raise OCRProcessingError(
                "Poppler is required for PDF processing. Install Poppler and add it to PATH, "
                "or set POPPLER_PATH to poppler's bin directory."
            ) from exc
        except (PDFPageCountError, PDFSyntaxError) as exc:
            raise OCRProcessingError(f"Unable to process PDF: {exc}") from exc
        except pytesseract.TesseractNotFoundError as exc:
            raise OCRProcessingError(
                "Tesseract executable not found. Install Tesseract OCR and/or set TESSERACT_CMD environment variable."
            ) from exc
        except FileNotFoundError as exc:
            raise OCRProcessingError(
                "A required OCR dependency was not found. Verify Poppler/Tesseract installation and PATH settings."
            ) from exc

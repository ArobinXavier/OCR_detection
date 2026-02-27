import os
from typing import List

import pytesseract
from pdf2image import convert_from_path
from PIL import Image


class OCREngine:
    def extract_text(self, file_path: str) -> str:
        ext = os.path.splitext(file_path)[1].lower()
        if ext == ".pdf":
            return self._extract_pdf_text(file_path)
        if ext in {".png", ".jpg", ".jpeg"}:
            return self._extract_image_text(file_path)
        if ext == ".txt":
            with open(file_path, "r", encoding="utf-8") as handle:
                return handle.read()
        raise ValueError(f"Unsupported file type: {ext}")

    def _extract_image_text(self, image_path: str) -> str:
        image = Image.open(image_path)
        return pytesseract.image_to_string(image)

    def _extract_pdf_text(self, pdf_path: str) -> str:
        pages: List[Image.Image] = convert_from_path(pdf_path)
        text_chunks = [pytesseract.image_to_string(page) for page in pages]
        return "\n".join(text_chunks)

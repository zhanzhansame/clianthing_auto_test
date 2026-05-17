from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pytesseract
from PIL import Image


@dataclass
class OcrDriver:
    """OCR adapter used when UIA cannot expose rendered text."""

    tesseract_cmd: Path | None = None
    language: str = "eng"

    def __post_init__(self) -> None:
        if self.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = str(self.tesseract_cmd)

    def read_image(self, path: Path) -> str:
        return pytesseract.image_to_string(Image.open(path), lang=self.language)

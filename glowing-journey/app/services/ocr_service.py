from __future__ import annotations

import io
from typing import Any, Optional

import anyio
from PIL import Image
import pytesseract

from app.config import Settings

try:
    from google.cloud import vision
except Exception:  # noqa: BLE001
    vision = None


class OCRService:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._vision_client: Optional[Any] = None

    async def extract_text(self, image_bytes: bytes) -> str:
        if self.settings.google_vision_key and vision is not None:
            return await self._extract_with_google(image_bytes)
        return await self._extract_with_tesseract(image_bytes)

    async def _extract_with_tesseract(self, image_bytes: bytes) -> str:
        def _run() -> str:
            with Image.open(io.BytesIO(image_bytes)) as img:
                img = img.convert("RGB")
                return pytesseract.image_to_string(img)

        return await anyio.to_thread.run_sync(_run)

    async def _extract_with_google(self, image_bytes: bytes) -> str:
        if vision is None:
            return await self._extract_with_tesseract(image_bytes)

        def _run() -> str:
            if self._vision_client is None:
                self._vision_client = vision.ImageAnnotatorClient()
            image = vision.Image(content=image_bytes)
            response = self._vision_client.document_text_detection(image=image)
            if response.error.message:
                raise RuntimeError(response.error.message)
            return response.full_text_annotation.text

        return await anyio.to_thread.run_sync(_run)

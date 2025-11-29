import base64
import re
from typing import Iterable


def decode_base64_image(data: str) -> bytes:
    try:
        return base64.b64decode(data, validate=True)
    except Exception as exc:  # noqa: BLE001
        raise ValueError("Invalid base64 image payload") from exc


def sanitize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    return text


def extract_urls(text: str) -> list[str]:
    pattern = re.compile(r"https?://\S+")
    return pattern.findall(text or "")


def chunk_text(text: str, max_chars: int = 4000) -> Iterable[str]:
    for i in range(0, len(text), max_chars):
        yield text[i : i + max_chars]

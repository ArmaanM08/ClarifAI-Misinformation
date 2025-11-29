from langdetect import detect, DetectorFactory

DetectorFactory.seed = 42


def detect_language(text: str) -> str | None:
    if not text:
        return None
    try:
        return detect(text)
    except Exception:  # noqa: BLE001
        return None

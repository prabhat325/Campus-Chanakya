"""Document & image text extraction service (pypdf / EasyOCR with safe fallback)."""

import io
from pathlib import Path


def extract_text_from_upload(filename: str, content: bytes) -> tuple[str, str]:
    """Extract text from uploaded .txt, .pdf, or image bytes. Returns (text, extractor_used)."""
    ext = Path(filename).suffix.lower()

    if ext in {".txt", ".md", ".csv"}:
        return content.decode("utf-8", errors="replace").strip(), "plain_text"

    if ext == ".pdf":
        try:
            from pypdf import PdfReader  # type: ignore

            reader = PdfReader(io.BytesIO(content))
            pages = [page.extract_text() or "" for page in reader.pages]
            extracted = "\n".join(pages).strip()
            if extracted:
                return extracted, "pypdf"
        except Exception:
            pass
        return (
            f"Uploaded PDF notice ({filename}). Enter or edit summary manually if OCR is unavailable.",
            "pdf_fallback",
        )

    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        try:
            import easyocr  # type: ignore

            reader = easyocr.Reader(["en"], gpu=False)
            results = reader.readtext(content, detail=0)
            extracted = " ".join(str(line) for line in results).strip()
            if extracted:
                return extracted, "easyocr"
        except Exception:
            pass
        return (
            f"Uploaded image notice ({filename}). Enter or edit summary manually if OCR is unavailable.",
            "image_fallback",
        )

    return content.decode("utf-8", errors="replace").strip(), "raw_fallback"

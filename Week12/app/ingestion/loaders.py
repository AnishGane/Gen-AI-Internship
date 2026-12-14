import io
from pathlib import Path

from pypdf import PdfReader

from Week12.app.core.errors import AppError

ALLOWED_EXTENSIONS = {".pdf", ".md", ".markdown", ".txt"}

def extract_pages(filename: str, data: bytes) -> list[tuple[int | None, str]]:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise AppError(
            f"Unsupported file type '{ext or 'none'}'. Upload PDF, Markdown (.md) or text (.txt).",
            400, "unsupported_type")
    if ext == ".pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise AppError("Encrypted PDFs are not supported.", 400, "encrypted_pdf")
            pages = [(i + 1, p.extract_text() or "") for i, p in enumerate(reader.pages)]
        except AppError:
            raise
        except Exception as exc:  # corrupt PDF etc.
            raise AppError("Could not read this PDF (it may be corrupt).", 400,
                           "bad_pdf") from exc
    else:
        pages = [(None, data.decode("utf-8", errors="replace"))]
    pages = [(p, t) for p, t in pages if t.strip()]
    if not pages:
        raise AppError("No extractable text found (scanned PDFs need OCR, which is not included).",
                       400, "no_text")
    return pages

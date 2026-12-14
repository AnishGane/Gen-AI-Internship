import re
from dataclasses import dataclass

SEPARATORS = ["\n\n", "\n", ". ", " "]

@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    doc_name: str
    page: int | None
    index: int
    text: str

def _split(text: str, size: int, seps: list[str]) -> list[str]:
    if len(text) <= size:
        return [text]
    if not seps:
        return [text[i:i + size] for i in range(0, len(text), size)]
    sep, rest = seps[0], seps[1:]
    parts = text.split(sep)
    out: list[str] = []
    for i, part in enumerate(parts):
        piece = part + (sep if i < len(parts) - 1 else "")
        out.extend(_split(piece, size, rest) if len(piece) > size else [piece])
    return out

def split_text(text: str, size: int, overlap: int) -> list[str]:
    """Split into chunks of at most `size` characters; consecutive chunks share ~`overlap`."""
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("chunk_size must be > 0 and 0 <= chunk_overlap < chunk_size")
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not text:
        return []
    chunks: list[str] = []
    cur = ""
    for piece in _split(text, size, SEPARATORS):
        if cur and len(cur) + len(piece) > size:
            chunks.append(cur.strip())
            room = max(0, size - len(piece))
            keep = min(overlap, room)
            cur = (cur[-keep:] if keep else "") + piece
        else:
            cur += piece
    if cur.strip():
        chunks.append(cur.strip())
    return [c for c in chunks if c]

def build_chunks(doc_id: str, doc_name: str, pages: list[tuple[int | None, str]],
                 size: int, overlap: int) -> list[Chunk]:
    chunks: list[Chunk] = []
    index = 0
    for page, text in pages:
        for piece in split_text(text, size, overlap):
            chunks.append(Chunk(f"{doc_id}:{page or 0}:{index}", doc_id, doc_name, page, index,
                                piece))
            index += 1
    return chunks

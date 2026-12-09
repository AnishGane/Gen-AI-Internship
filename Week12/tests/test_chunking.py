import pytest

from Week12.app.ingestion.chunking import build_chunks, split_text

def test_chunks_respect_size():
    text = ("Sentence number one is here. " * 80).strip()
    chunks = split_text(text, 200, 30)
    assert len(chunks) > 1
    assert all(len(c) <= 200 for c in chunks)

def test_overlap_shared_between_neighbours():
    text = " ".join(f"word{i}" for i in range(300))
    chunks = split_text(text, 200, 40)
    assert chunks[0][-10:].strip().split()[-1] in chunks[1]

def test_invalid_overlap_rejected():
    with pytest.raises(ValueError):
        split_text("abc", 100, 100)

def test_metadata_is_stable_and_complete():
    pages = [(1, "alpha " * 100), (2, "beta " * 100)]
    chunks = build_chunks("doc1", "f.pdf", pages, 200, 20)
    assert {c.page for c in chunks} == {1, 2}
    assert all(c.doc_name == "f.pdf" and c.doc_id == "doc1" for c in chunks)
    assert len({c.chunk_id for c in chunks}) == len(chunks)
    assert build_chunks("doc1", "f.pdf", pages, 200, 20)[0].chunk_id == chunks[0].chunk_id

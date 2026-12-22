"""Chunk documents by heading / paragraph with overlap."""
from dataclasses import dataclass

@dataclass
class Chunk:
    doc_id: str
    chunk_id: str
    text: str
    source: str

def chunk_text(doc_id, source, text, max_chars=800, overlap=120):
    paras=[p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf)+len(p)+2 > max_chars and buf:
            chunks.append(buf); buf = buf[-overlap:] + "\n\n" + p if overlap else p
        else:
            buf = (buf+"\n\n"+p) if buf else p
    if buf: chunks.append(buf)
    return [Chunk(doc_id, f"{doc_id}#{i}", c, source) for i,c in enumerate(chunks)]

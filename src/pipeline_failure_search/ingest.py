"""Load runbooks and logs. Logs get redacted before chunking, always."""
from pathlib import Path
from .chunking import chunk_text
from .redact import redact

def load_corpus(paths):
    chunks=[]
    for base in paths:
        base=Path(base)
        if not base.exists():
            raise FileNotFoundError(f"data path not found: {base}")
        files=[base] if base.is_file() else sorted(base.rglob("*"))
        for p in files:
            if p.suffix.lower() in {".md",".txt",".log"} and p.is_file():
                text = redact(p.read_text(errors="ignore"))
                chunks += chunk_text(p.stem, str(p), text)
    return chunks

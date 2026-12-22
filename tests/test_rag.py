import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from pipeline_failure_search.chunking import chunk_text
from pipeline_failure_search.ingest import load_corpus
from pipeline_failure_search.retrieval import BM25Index, answer
from pipeline_failure_search.evaluate import hit_at_k
from pipeline_failure_search.cli import LABELLED

ROOT=Path(__file__).resolve().parents[1]

def test_chunking():
    cs=chunk_text("d","d.md","para one\n\npara two", max_chars=20)
    assert cs and cs[0].chunk_id=="d#0"

def test_retrieval_finds_oom_runbook():
    idx=BM25Index(load_corpus([ROOT/"data/runbooks", ROOT/"data/logs"]))
    top=idx.search("spark executor out of memory shuffle",3)
    assert top and top[0][1].doc_id=="spark-oom"

def test_answer_has_citations():
    idx=BM25Index(load_corpus([ROOT/"data/runbooks"]))
    out=answer("schema drift", idx.search("schema drift column renamed",2))
    assert "[schema-drift#" in out

def test_hit_at_k():
    idx=BM25Index(load_corpus([ROOT/"data/runbooks", ROOT/"data/logs"]))
    assert hit_at_k(idx, LABELLED, 3) >= 0.75

def test_no_hits():
    idx=BM25Index(load_corpus([ROOT/"data/runbooks"]))
    assert "No relevant" in answer("zzzqqq", idx.search("zzzqqq",3))

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from pipeline_failure_search.ingest import load_corpus
from pipeline_failure_search.retrieval import BM25Index, expand_query

ROOT = Path(__file__).resolve().parents[1]

def test_expand_query_adds_spelled_out_terms():
    tokens = expand_query("executor oom during shuffle")
    assert "oom" in tokens
    for word in ("out", "of", "memory"):
        assert word in tokens

def test_expand_query_leaves_unknown_terms_alone():
    assert expand_query("spark shuffle skew") == ["spark", "shuffle", "skew"]

def test_oom_query_finds_log_line_without_the_abbreviation():
    # The log says "executor lost out of memory" and never writes
    # "oom"; before expansion this query only matched the runbook
    # whose title contains OOM.
    idx = BM25Index(load_corpus([ROOT/"data/runbooks", ROOT/"data/logs"]))
    doc_ids = [c.doc_id for _, c in idx.search("oom", 5)]
    assert "spark-oom" in doc_ids
    assert "pipeline-failures" in doc_ids

def test_dedupe_query_finds_duplicates_runbook():
    idx = BM25Index(load_corpus([ROOT/"data/runbooks", ROOT/"data/logs"]))
    top = idx.search("dedupe after retries", 3)
    assert top and top[0][1].doc_id == "duplicates"

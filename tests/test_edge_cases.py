import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from pipeline_failure_search.ingest import load_corpus
from pipeline_failure_search.retrieval import BM25Index, answer
from pipeline_failure_search.redact import redact
from pipeline_failure_search.cli import main

def test_missing_data_dir(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_corpus([tmp_path/"nope"])

def test_empty_query_cli_exits():
    with pytest.raises(SystemExit):
        main(["ask",""])

def test_malformed_log_lines(tmp_path):
    p=tmp_path/"bad.log"
    p.write_bytes(b"\xff\xfe broken \x00 lines\n\nspark executor out of memory shuffle\n")
    idx=BM25Index(load_corpus([tmp_path]))
    assert idx.search("spark executor memory",3)

def test_redaction_variants():
    out=redact("api_key=abc123 token: xyz bearer abc.def-123 password=hunter2")
    for secret in ("abc123","xyz","hunter2"):
        assert secret not in out

def test_no_hits_message():
    idx=BM25Index(load_corpus([Path(__file__).resolve().parents[1]/"data/runbooks"]))
    assert "No relevant" in answer("zzzqqq", idx.search("zzzqqq",3))

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from pipeline_failure_search.redact import redact
from pipeline_failure_search.safety import DryRun, OutcomeLog
from pipeline_failure_search.chunking import Chunk

def test_redacts_password_and_key():
    out = redact("connect password=hunter2 key AKIAIOSFODNN7EXAMPLE")
    assert "hunter2" not in out and "AKIA" not in out

def test_dry_run_caps_payload():
    big = Chunk("d","d#0","x"*20000,"d.md")
    assert not DryRun("q",[big],True).ok()
    small = Chunk("d","d#0","short","d.md")
    assert DryRun("q",[small],False).ok()

def test_outcome_log_records():
    log=OutcomeLog(); log.record("q",["a#0"],"extractive")
    assert "a#0" in log.dump()

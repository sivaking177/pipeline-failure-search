# Validation report

Run on 2026-12-21 (America/New_York), from a clean checkout of this
folder, the way someone pulling the repo would do it.

## Environment

- Python 3.12.3, pip 24.0, pytest 9.2.0
- Fresh virtualenvs (two: editable install, plain install), no
  `ANTHROPIC_API_KEY` set, so answers are the extractive/cited path
- Linux x86_64. Not tested on macOS/Windows or other Python versions;
  `pyproject.toml` declares 3.10+

## What I ran

```bash
python -m venv .venv
pip install -e ".[dev]"
pytest -q
pipeline-failure-search ask "spark executor out of memory during shuffle"
pipeline-failure-search ask "consumer lag one partition"
pipeline-failure-search eval
PYTHONPATH=src python -m pipeline_failure_search ask "spark executor out of memory during shuffle"
pip install .            # second venv, non-editable
pipeline-failure-search eval
```

## Results

- Install: pass, both editable and plain. Console script
  `pipeline-failure-search` is created (this was missing before this
  run; added to `pyproject.toml` along with explicit setuptools
  config, plus `__main__.py` so `python -m pipeline_failure_search`
  works).
- Tests: **13 passed, 0 failed** (8 existing + 5 edge-case tests
  added in `tests/test_edge_cases.py`).
- README commands: all run as written after updating the README to
  the install + console-script flow. First hit for the Spark query is
  `spark-oom#0` (score 10.65), Kafka query returns `kafka-lag#0`
  (8.94), both with citations.
- Eval: `hit@3 = 1.00 on 4 labelled queries`. Small synthetic corpus,
  so this proves the harness runs, not that retrieval is good in
  general.

## Edge cases checked

- Empty query: CLI exits 2 with a usage error instead of a blank
  answer (fixed in this run).
- No hits (`zzzqqq nonsense`): prints "No relevant runbook sections
  found", exit 0.
- Missing data dir (`--data data/nope`): exits 2 with
  `error: data path not found: data/nope` (previously silently
  returned an empty corpus; fixed in `ingest.py`).
- `-k 0`: exits 2, `-k must be at least 1`.
- Malformed log lines: binary garbage / NUL bytes in a `.log` file
  load without crashing and the readable lines are still searchable
  (test).
- Secret redaction: `password=`, `api_key=`, `token:`, bearer token,
  and AWS-style keys are scrubbed before indexing (tests). It is
  regex-based, so it will miss formats it does not know.
- Dry-run cap: payload over 12,000 chars fails `DryRun.ok()`, small
  payload passes (test).

## Known limits

- BM25 is word matching, not meaning. Synonyms and abbreviations
  ("OOM" vs "out of memory") only match if both appear in the text.
- Sample runbooks/logs are invented and tiny (6 runbooks, 1 log file,
  4 labelled queries). Numbers above say nothing about real corpora.
- Claude synthesis path was not exercised (no API key in this run);
  only the no-key extractive path is validated here.
- No persistence, auth, or UI. Index is rebuilt in memory per run,
  fine at this size, slow on a large corpus.

## Update — 2026-12-23 (America/New_York)

Change: query abbreviation expansion. `expand_query` in
`retrieval.py` adds spelled-out terms for a small hand-written map
(oom, gc, dlq, cdc, dedupe) before BM25 scoring, so "oom" matches a
log line that only says "out of memory". One labelled eval query
added in abbreviation form ("executor oom killed shuffle").

Ran, fresh virtualenv, no `ANTHROPIC_API_KEY`:

```bash
python -m venv .venv
pip install -e ".[dev]"
pytest -q
pipeline-failure-search ask "spark executor out of memory during shuffle"
pipeline-failure-search ask "consumer lag one partition"
pipeline-failure-search eval
PYTHONPATH=src python -m pipeline_failure_search ask "spark executor out of memory during shuffle"
```

Results (Python 3.12.3, pytest 9.2.0):

- Tests: **17 passed, 0 failed** (13 existing + 4 new in
  `tests/test_expansion.py`).
- README commands: all run as written. Spark query first hit
  `spark-oom#0` (10.65), Kafka query `kafka-lag#0` (8.94) — unchanged
  from Dec 21, expansion does not disturb spelled-out queries.
- Eval: `hit@3 = 1.00 on 5 labelled queries` (was 4).
- Spot check: `ask "oom"` now returns `spark-oom#0` (5.35) and the
  `pipeline-failures#0` log chunk (3.32), which never contains the
  abbreviation. Before this change only the runbook matched.

Limits unchanged: the map is five entries I chose by hand, not
learned synonyms; anything outside it still matches literally.

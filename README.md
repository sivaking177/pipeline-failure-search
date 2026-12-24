# Pipeline Failure Search

I built this after one too many 2am incidents where the fix was sitting
in a runbook nobody could find fast enough. It indexes pipeline
runbooks and failure logs, retrieves the sections that actually match
your question, and answers with citations so you can check the source
before you run anything in production.

It runs with no API key. Retrieval is BM25 (pure Python, no downloads)
and answers quote the retrieved sections. If you set
`ANTHROPIC_API_KEY`, it will use Claude to synthesise an answer from
the same retrieved chunks, still with citations.

## Try it

From the repo root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
pipeline-failure-search ask "spark executor out of memory during shuffle"
pipeline-failure-search ask "consumer lag one partition"
pipeline-failure-search eval
```

No install needed if you prefer:
`PYTHONPATH=src python -m pipeline_failure_search ask "spark executor out of memory during shuffle"`

`eval` prints hit@k over a small labelled set. It is 1.00 on the
sample corpus, which mostly proves the harness works; the corpus is
tiny and synthetic, so do not read more into it than that.

## How it works

Runbooks and logs are redacted (passwords, keys, bearer tokens),
chunked by paragraph with overlap, and indexed with BM25. Known
abbreviations in the query are expanded first (`oom` also searches
"out of memory", `dlq` searches "dead letter queue"), because people
type the short form and runbooks spell it out. A query
retrieves top-k chunks; the answer cites them as `[doc#chunk]`.
Before any external LLM call there is a dry-run check on payload size,
and every query is outcome-logged. Design notes in `DESIGN.md`.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

Validation run and results: see `VALIDATION.md`.

## Limitations, honestly

- BM25 matches words, not meaning. A small hand-written expansion map
  covers common abbreviations (oom, gc, dlq, cdc, dedupe); anything
  outside it still only matches literally. Dense embeddings are next.
- Sample data is invented. Real runbooks are messier.
- No UI, no auth, no persistence. It is a CLI core, on purpose.

Python 3.10+, standard library only. Optional: `anthropic`.

# Design notes

Why BM25 first: I wanted this to run on a laptop with no keys and no
downloads, and to be debuggable. When retrieval is wrong I can print the
scores and see exactly why. Embeddings are the obvious next step, but
they make failures harder to explain, so they come after the eval
harness, not before.

Safety bits (inspired by Freefall-style agent guardrails, written from
scratch here):
- dry-run before any external LLM call: what chunks, how many chars
- least-data: cap context size, redact secrets out of logs at ingest
- confirm risky steps: nothing in this tool writes to production, and
  the backfill runbook says the same for humans
- outcome logging: every query records hits and mode, so bad answers
  can be traced back to bad retrieval vs bad synthesis

What I would do next, in order: dense retrieval behind the same
interface, a bigger labelled eval set from real incidents, then a small
HTTP API. Not a UI yet; CLI is enough to learn whether retrieval is good.

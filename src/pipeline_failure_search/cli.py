"""CLI: python -m pipeline_failure_search.cli ask "why did the spark job OOM?" """
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline_failure_search.ingest import load_corpus
from pipeline_failure_search.retrieval import BM25Index, answer
from pipeline_failure_search.evaluate import hit_at_k

LABELLED=[("spark executor out of memory shuffle","spark-oom"),
          ("schema drift column renamed downstream","schema-drift"),
          ("late arriving data watermark backfill","late-data"),
          ("duplicate records deduplication primary key","duplicates"),
          # abbreviation form on purpose: exercises query expansion
          ("executor oom killed shuffle","spark-oom")]

def main(argv=None):
    ap=argparse.ArgumentParser(prog="pipeline-failure-search")
    ap.add_argument("command", choices=["ask","eval"])
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--data", nargs="+", default=["data/runbooks","data/logs"])
    ap.add_argument("-k", type=int, default=3)
    a=ap.parse_args(argv)
    if a.k < 1:
        ap.error("-k must be at least 1")
    if a.command=="ask" and not a.query.strip():
        ap.error('ask needs a query, e.g. ask "spark executor out of memory"')
    try:
        index=BM25Index(load_corpus(a.data))
    except FileNotFoundError as e:
        print(f"error: {e}", file=sys.stderr); raise SystemExit(2)
    if a.command=="eval":
        print(f"hit@{a.k} = {hit_at_k(index, LABELLED, a.k):.2f} on {len(LABELLED)} labelled queries")
    else:
        print(answer(a.query, index.search(a.query, a.k)))
if __name__=="__main__": main()

"""Small guardrails, borrowed in spirit from Freefall-style agent safety.

Idea is simple: before anything leaves this process (an LLM call, a file
write), do a dry run, show what would be sent, and log the outcome.
Nothing here copies Freefall code; it is the same checklist applied to RAG.
"""
import json, time
from dataclasses import dataclass, field

@dataclass
class DryRun:
    query: str
    chunks_to_send: list
    external_call: bool
    estimated_chars: int = 0
    def __post_init__(self):
        self.estimated_chars = sum(len(c.text) for c in self.chunks_to_send)
    def ok(self, max_chars=12000):
        # least-data: cap context, refuse absurd payloads instead of truncating silently
        return self.estimated_chars <= max_chars

@dataclass
class OutcomeLog:
    entries: list = field(default_factory=list)
    def record(self, query, hit_ids, mode, ok=True):
        self.entries.append({"ts": round(time.time(),3), "query": query,
                             "hits": hit_ids, "mode": mode, "ok": ok})
    def dump(self):
        return "\n".join(json.dumps(e) for e in self.entries)

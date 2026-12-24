"""BM25 retrieval — no API key, no heavy deps. Optional Claude answer synthesis."""
import math, os, re
from collections import Counter

def tokenize(t): return re.findall(r"[a-z0-9_]+", t.lower())

# People type abbreviations; runbooks spell them out. Expand the query
# (not the documents) so "oom" also matches "out of memory" in a log
# line that never uses the abbreviation. Deliberately small and
# domain-specific: a wrong expansion hurts precision more than a
# missing one hurts recall, and every entry here is one I have
# actually typed during an incident.
EXPANSIONS = {
    "oom": "out of memory",
    "gc": "garbage collection",
    "dlq": "dead letter queue",
    "cdc": "change data capture",
    "dedupe": "deduplicate deduplication duplicates",
}

def expand_query(query):
    """Query tokens plus expansions for known abbreviations."""
    tokens = tokenize(query)
    for t in list(tokens):
        if t in EXPANSIONS:
            tokens += tokenize(EXPANSIONS[t])
    return tokens

class BM25Index:
    def __init__(self, chunks, k1=1.5, b=0.75):
        self.chunks=chunks; self.k1=k1; self.b=b
        self.docs=[tokenize(c.text) for c in chunks]
        self.avgdl=sum(len(d) for d in self.docs)/max(len(self.docs),1)
        df=Counter()
        for d in self.docs: df.update(set(d))
        n=len(self.docs)
        self.idf={t: math.log(1+(n-c+0.5)/(c+0.5)) for t,c in df.items()}
    def search(self, query, k=5):
        q=expand_query(query); scored=[]
        for chunk, doc in zip(self.chunks, self.docs):
            tf=Counter(doc); dl=len(doc); score=0.0
            for t in q:
                if t not in tf: continue
                score += self.idf.get(t,0) * tf[t]*(self.k1+1)/(tf[t]+self.k1*(1-self.b+self.b*dl/self.avgdl))
            if score>0: scored.append((score, chunk))
        return sorted(scored, key=lambda x:-x[0])[:k]

def answer(query, hits):
    """Extractive cited answer by default; Claude synthesis if ANTHROPIC_API_KEY set."""
    if not hits: return "No relevant runbook sections found. Try different keywords."
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            import anthropic  # optional dep
            ctx="\n\n".join(f"[{c.chunk_id}] {c.text}" for _,c in hits)
            msg=anthropic.Anthropic().messages.create(model="claude-sonnet-4-5", max_tokens=600,
                messages=[{"role":"user","content":f"Answer using only these sources, cite [chunk_id]:\n{ctx}\n\nQ: {query}"}])
            return msg.content[0].text
        except Exception as e:
            pass  # fall through to extractive
    lines=[f"Based on {len(hits)} retrieved section(s):"]
    for score,c in hits:
        lines.append(f"\n[{c.chunk_id}] ({c.source}, score {score:.2f})\n{c.text[:500]}")
    return "\n".join(lines)

"""Retrieval evaluation: hit@k over labelled queries."""
def hit_at_k(index, labelled, k=3):
    if not labelled: return 0.0
    hits=0
    for query, expected_doc in labelled:
        top=[c.doc_id for _,c in index.search(query,k)]
        hits += expected_doc in top
    return hits/len(labelled)

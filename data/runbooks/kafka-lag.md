# Kafka Consumer Lag Runbook

Symptom: consumer lag grows, downstream tables go stale, rebalance storms in logs.

First check whether lag is one partition or all of them. One hot partition usually means a skewed key; all partitions usually means the consumer is just slow or a downstream sink is blocking.

Fix: scale consumers up to partition count, raise max.poll.records carefully, fix the slow sink first. Do not just reset offsets; that hides data loss.

# Duplicate Records Runbook

Symptom: row counts inflate, primary key duplicates after retries.

Fix: deduplicate on primary key plus event timestamp, make writes idempotent with merge, check producer retry logic and exactly-once settings in Kafka consumers.

Prevention: uniqueness data-quality check gating publish.
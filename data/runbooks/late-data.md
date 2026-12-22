# Late Arriving Data Runbook

Symptom: daily aggregates undercount because events arrive after the watermark.

Fix: extend watermark, run idempotent backfill for affected dates, use merge/upsert on event id so reprocessing does not double count.

Prevention: monitor event-time vs processing-time lag per source.
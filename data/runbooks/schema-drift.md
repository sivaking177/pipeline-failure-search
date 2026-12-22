# Schema Drift Runbook

Symptom: downstream job fails after a column is renamed or type changes in the source table.

Fix: pin schema in the ingestion contract, run schema diff in CI, quarantine records that fail validation, backfill affected partitions after mapping old to new column names.

Prevention: schema registry with backward-compatibility checks on every producer change.
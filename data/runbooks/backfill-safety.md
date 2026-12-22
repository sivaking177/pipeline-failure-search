# Safe Backfill Checklist

Backfills have caused more damage here than the original incidents. Dry-run the backfill first: print partitions, row counts, and target tables. Confirm anything that overwrites production data. Log start, end, and rows written so the next person can audit it.

Make writes idempotent (merge on primary key) so a rerun is boring instead of scary.

# Spark Executor OOM Runbook

Symptom: executor out of memory during shuffle, GC overhead, container killed by YARN.

Fix: increase spark.executor.memory, reduce shuffle partitions, enable adaptive query execution, avoid collect() on large frames, salt skewed keys. Check skew with stage task duration percentiles before raising memory.

Prevention: alert on executor memory headroom and skewed partitions in pipeline logs.
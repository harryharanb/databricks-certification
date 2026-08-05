# Domain 6 — Troubleshooting, Monitoring, and Optimization

**Weight: 10% · ~5 of 45 questions**

> ⚠️ **New section in the May 2026 exam.** Troubleshooting didn't exist as its own domain before.

## Official objectives

1. **Identify trends in job performance** using the **Lakeflow Jobs run history view** to compare current execution times against **historical baselines**.
2. Use the **Lakeflow Jobs UI to monitor pipeline health** by interpreting **job statuses**, viewing **DAG-based task graphs to spot upstream blockers**, and tracking **pipeline run times and failure rates**.
3. Identify common **performance bottlenecks such as data skew, shuffling, and disk spilling** by interpreting **stage-level metrics in the Spark UI**.
4. Understand the features of **Liquid Clustering and predictive optimization**.
5. **Diagnose cluster startup failures, library conflicts, and out-of-memory issues**.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Jobs monitoring & run history | [`01-jobs-monitoring.md`](01-jobs-monitoring.md) | 1, 2 |
| 2 | Navigating the Spark UI | [`02-spark-ui.md`](02-spark-ui.md) | 3 |
| 3 | Skew, shuffle & spill ⭐⭐ | [`03-skew-shuffle-spill.md`](03-skew-shuffle-spill.md) | 3 |
| 4 | Liquid clustering ⭐ | [`04-liquid-clustering.md`](04-liquid-clustering.md) | 4 |
| 5 | Predictive optimization ⭐ | [`05-predictive-optimization.md`](05-predictive-optimization.md) | 4 |
| 6 | Cluster diagnostics ⭐ | [`06-cluster-diagnostics.md`](06-cluster-diagnostics.md) | 5 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## ⭐ Good news: you've already covered part of this

**Objectives 1 and 2 are Lakeflow Jobs monitoring** — the run history view, DAG task graphs, job statuses, and failure tracking. That material lives in **Domain 4** → [`../04-lakeflow-jobs/08-monitoring-repair.md`](../04-lakeflow-jobs/08-monitoring-repair.md).

File `01-jobs-monitoring.md` here is a **focused recap** of that content through a troubleshooting lens rather than a duplicate. **Read the Domain 4 file first** if you haven't.

So the genuinely new material is objectives **3, 4, and 5** — Spark UI, liquid clustering, predictive optimization, and cluster failures.

## Where the questions concentrate

⭐ **Objective 3 is the highest-value target.** The official sample question set opens with a **data skew question** whose answer requires reading stage-level Spark UI metrics — see `03-skew-shuffle-spill.md`. Another sample question covers **cluster configuration for concurrency**, which touches objective 5.

Priority: **03 → 06 → 04/05 → 02 → 01**

## Suggested study order

1. **Recap:** 01 (quick — you know this from Domain 4)
2. **The core:** 02 → 03 (spend the most time here)
3. **Optimization features:** 04 → 05
4. **Failure diagnosis:** 06
5. `CHEATSHEET.md`, then `SELF-CHECK.md`

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [Diagnose cost and performance with the Spark UI](https://docs.databricks.com/aws/en/optimizations/spark-ui-guide/) · [Debugging with the Spark UI](https://docs.databricks.com/aws/en/compute/troubleshooting/debugging-spark-ui)
- [Liquid clustering](https://docs.databricks.com/aws/en/delta/clustering) · [Predictive optimization](https://docs.databricks.com/aws/en/optimizations/predictive-optimization)
- [Compute troubleshooting](https://docs.databricks.com/aws/en/compute/troubleshooting/) · [Cluster termination error codes](https://docs.databricks.com/aws/en/compute/troubleshooting/cluster-error-codes) · [Query watchdog](https://docs.databricks.com/aws/en/compute/troubleshooting/query-watchdog)
- [Monitor Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/monitor) · [Adaptive Query Execution](https://docs.databricks.com/aws/en/optimizations/aqe)

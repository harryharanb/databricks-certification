# §6 — Cost & Performance Optimization

> Partial overlap. Three new topics; two objectives link back.

## Official objectives

1. 🔗 "Understand how / why using **Unity Catalog managed tables** reduces operations Overhead and maintenance burden."
2. ⭐ / 🔗 "Understand delta optimization techniques, such as **deletion vectors** ⭐ and **liquid clustering** 🔗."
3. ⭐ "Understand the optimization techniques used by Databricks to ensure the performance of queries on large datasets (**data skipping, file pruning**, etc.)."
4. ⭐⭐ "Apply **Change Data Feed (CDF)** to address specific limitations of streaming tables and enhance latency."
5. ⭐ / 🔗 "Use the **query profile** to analyze the query and identify bottlenecks, such as bad data skipping, inefficient types of joins, and data shuffling."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Deletion vectors ⭐ | [`01-deletion-vectors.md`](01-deletion-vectors.md) |
| 2 | Data skipping and file pruning ⭐ | [`02-data-skipping.md`](02-data-skipping.md) |
| 3 | Change Data Feed ⭐⭐ | [`03-change-data-feed.md`](03-change-data-feed.md) |
| 4 | Query profile | [`04-query-profile.md`](04-query-profile.md) |

## 🔗 Already covered

| Topic | Where |
|---|---|
| Managed vs. external tables | [`../../de-associate/07-governance/01-managed-vs-external.md`](../../de-associate/07-governance/01-managed-vs-external.md) |
| Predictive optimization — `OPTIMIZE`/`VACUUM`/`ANALYZE` | [`../../de-associate/06-troubleshooting/05-predictive-optimization.md`](../../de-associate/06-troubleshooting/05-predictive-optimization.md) |
| Liquid clustering — syntax, `CLUSTER BY AUTO`, 4-key max | [`../../de-associate/06-troubleshooting/04-liquid-clustering.md`](../../de-associate/06-troubleshooting/04-liquid-clustering.md) |
| Skew, shuffle, spill; AQE | [`../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md) |

## The thread ⭐

Three of these topics turn out to be **the same argument for managed tables**:

| Feature | Managed table advantage |
|---|---|
| **Data skipping** | ⭐ **No 32-column statistics limit** |
| **Deletion vectors + `REORG`** | Predictive optimization runs the follow-up maintenance |
| **Liquid clustering** | `CLUSTER BY AUTO` needs predictive optimization |

⭐⭐ **Objective 1 asks *why* managed tables reduce overhead. Objectives 2 and 3 are the answer** — the optimizations that only work properly, or work automatically, on managed tables.

**CDF is the odd one out** and belongs with §1's `AUTO CDC`: it exists here because you **cannot stream from an `AUTO CDC` target**, so downstream consumers read its change feed instead.

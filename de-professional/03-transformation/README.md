# §3 — Data Transformation, Cleansing, and Quality

> Partial overlap. Two objectives, each half-new.

## Official objectives

1. ⭐ / 🔗 "Write efficient Spark SQL and PySpark code to apply advanced data transformations, including **window functions**, joins, and aggregations, to manipulate and analyze large Datasets."
2. ⭐ "Develop a **quarantining process** for bad data with Lakeflow Spark Declarative Pipelines, or autoloader in classic jobs."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Advanced window functions ⭐ | [`01-window-functions.md`](01-window-functions.md) |
| 2 | Quarantining bad data ⭐ | [`02-quarantine.md`](02-quarantine.md) |

## 🔗 Already covered

| Topic | Where |
|---|---|
| Joins and unions — 7 join types, broadcast, `union` vs `UNION ALL` | [`../../de-associate/03-transformation/03-joins-unions.md`](../../de-associate/03-transformation/03-joins-unions.md) |
| Aggregations, `distinct` vs `dropDuplicates`, `approx_count_distinct` | [`../../de-associate/03-transformation/05-dedup-aggregation.md`](../../de-associate/03-transformation/05-dedup-aggregation.md) |
| Columns, rows, arrays — `split`, `explode`, nested/JSON | [`../../de-associate/03-transformation/04-columns-rows-arrays.md`](../../de-associate/03-transformation/04-columns-rows-arrays.md) |
| Bronze → silver cleaning — nulls, type standardization | [`../../de-associate/03-transformation/01-cleaning-silver.md`](../../de-associate/03-transformation/01-cleaning-silver.md) |
| Expectations and constraints | [`../../de-associate/03-transformation/08-data-quality.md`](../../de-associate/03-transformation/08-data-quality.md) |
| Tuning parameters and AQE | [`../../de-associate/03-transformation/06-tuning-parameters.md`](../../de-associate/03-transformation/06-tuning-parameters.md) |

## What actually changed

**Window functions** are named as an objective here; in the Associate they appear only as a deduplication technique. The Professional depth is in **frames** — the default changes when you add an `orderBy`, and `ROWS` and `RANGE` behave differently on ties.

**Quarantining** is a process, not a mechanism. The Associate covers `_rescued_data` and the three expectation actions; this asks you to combine them so bad records are **isolated and inspectable** rather than counted and discarded.

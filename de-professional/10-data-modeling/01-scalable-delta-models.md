# 10.1 — Scalable Delta models

> **Objective:** "Design and implement **scalable data models using Delta Lake** to manage large datasets."

The Associate covers *what* Delta is. This is about designing for scale up front.

---

## Table type by change pattern ⭐

The first design decision is which object type each table should be — and it follows from **how the data changes**, not from what layer it sits in.

| Change pattern | Object | Why |
|---|---|---|
| **Append-only** (events, facts) | ⭐ **Streaming table** | Refresh evaluates only new rows and appends |
| **Keyed upserts** (dimensions) | ⭐ **`AUTO CDC`** | Explicit `KEYS` + `SEQUENCE BY` |
| **Derived aggregate** | ⭐ **Materialized view** | Incremental refresh, cached results |
| **Always-current projection** | **View** | No storage, no staleness |
| **General-purpose** | **Table** | You manage the writes |

> Full comparison: [`../../de-associate/03-transformation/07-gold-layer-objects.md`](../../de-associate/03-transformation/07-gold-layer-objects.md)

---

## Managed over external ⭐

The §6 objective says it directly — UC **managed tables reduce operational overhead**. For a large-dataset design that means:

| Managed | External |
|---|---|
| ⭐ **Predictive optimization** runs `OPTIMIZE`, `VACUUM`, `ANALYZE` automatically | ⚠️ **You schedule all of it** |
| Statistics columns chosen intelligently, **no 32-column limit** | ⚠️ Limited to the **first 32 columns** |
| `DROP` deletes data (7-day recovery) | `DROP` leaves files behind |

⭐ **The statistics difference is the one that bites at scale.** External tables collect stats on the first 32 columns only; managed tables use predictive optimization to pick columns without that cap. On a wide table, that's the difference between data skipping working and not.

> [`../06-cost-performance/02-data-skipping.md`](../06-cost-performance/02-data-skipping.md) · [`../../de-associate/07-governance/01-managed-vs-external.md`](../../de-associate/07-governance/01-managed-vs-external.md)

---

## Table features worth enabling ⭐

For a table you expect to grow:

| Property | Why |
|---|---|
| ⭐ `delta.enableDeletionVectors` | `DELETE`/`UPDATE`/`MERGE` mark rows in metadata instead of rewriting whole Parquet files |
| ⭐ `delta.enableRowTracking` | Required for **materialized view incremental refresh** downstream |
| `delta.enableChangeDataFeed` | Row-level change capture for downstream incremental consumers |
| ⭐ `CLUSTER BY` | Layout that stays changeable, unlike partitioning |

```sql
CREATE TABLE fact_sales (
  sale_id      BIGINT,
  sale_date    DATE,
  customer_key BIGINT,
  amount       DECIMAL(12,2)
)
CLUSTER BY (sale_date, customer_key)
TBLPROPERTIES (
  'delta.enableDeletionVectors' = true,
  'delta.enableRowTracking'     = true
);
```

⚠️ **`delta.enableRowTracking` is easy to forget and expensive to discover late.** Without it, materialized views built on this table fall back to full recompute — see [`../../deep-dives/01-mv-incremental-refresh.md`](../../deep-dives/01-mv-incremental-refresh.md).

---

## Types at scale

| Choice | Reason |
|---|---|
| ⭐ **`DECIMAL` not `DOUBLE` for money** | ⚠️ `SUM`/`AVG` on `FLOAT`/`DOUBLE` **cannot be incrementally maintained** by materialized views — floating-point addition isn't associative |
| **`DATE` alongside `TIMESTAMP`** | A date column is a usable partition/cluster key; a timestamp is far too granular |
| ⭐ **Frequently filtered fields as real columns** | Statistics, partitioning and clustering **do not reach inside JSON strings or maps** |
| **`VARIANT` for evolving JSON** | Better read performance than JSON strings (DBR 15.3+) |

> [`../../de-associate/02-ingestion/09-semi-structured.md`](../../de-associate/02-ingestion/09-semi-structured.md)

---

## File sizing

⚠️ **Sample question 7 `[OFFICIAL]`** — writing 1 TB of JSON to Parquet with 512 MB target part-files, where Delta's auto-optimize isn't available:

> ⭐ **Answer: C — set `spark.sql.files.maxPartitionBytes` to 512 MB**, then ingest, transform and write.

Why: it sizes the **input** partitions, so the output follows **without rearranging data**. The alternatives (`repartition`, `coalesce`) all shuffle — which the question explicitly rules out with "without rearranging the data."

⭐ **On Delta, this is mostly moot** — auto-optimize, auto-compaction, and predictive optimization handle file sizing. The question is really testing whether you know what to do when those aren't available.

---

## 🔑 Remember

- ⭐ **Pick the object type from the change pattern**: append → streaming table · keyed upsert → `AUTO CDC` · aggregate → materialized view
- ⭐ **Managed tables** get predictive optimization and **no 32-column statistics limit**
- Enable ⭐ **deletion vectors** (cheap deletes) and ⭐ **row tracking** (downstream incremental refresh) on large tables
- ⚠️ **Row tracking is required for MV incremental refresh** — expensive to discover late
- ⭐ **`DECIMAL` not `DOUBLE` for money** — `DOUBLE` aggregates block incremental refresh
- ⭐ **Promote frequently-filtered fields to real columns** — stats don't reach inside JSON/maps
- ⭐ **`spark.sql.files.maxPartitionBytes` sizes output without shuffling**; `repartition`/`coalesce` rearrange (sample Q7)

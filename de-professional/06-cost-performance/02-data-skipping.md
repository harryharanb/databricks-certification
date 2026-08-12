# 6.2 — Data skipping and file pruning ⭐

> **Objective:** "Understand the optimization techniques used by Databricks to ensure the performance of queries on large datasets (**data skipping, file pruning**, etc.)."
>
> Source: [Data skipping](https://docs.databricks.com/aws/en/delta/data-skipping)

---

## How it works ⭐

Databricks **automatically collects per-file statistics** when writing Delta or managed Iceberg tables:

- **Minimum** and **maximum** values per column
- **Null counts**
- **Record totals**

These let the engine "**skip irrelevant files**" — if a file's `max(order_date)` is before your `WHERE` predicate's lower bound, it is never opened.

```
   Query: WHERE order_date = '2026-03-15'

   file_001  min 2026-01-01  max 2026-01-31   ⏭  skipped
   file_002  min 2026-02-01  max 2026-02-28   ⏭  skipped
   file_003  min 2026-03-01  max 2026-03-31   ✅  read
```

⭐ **Data skipping is free and automatic — but only for columns that have statistics.** That's the entire practical concern.

---

## ⭐⭐ The 32-column limit

| Table type | Statistics coverage |
|---|---|
| ⚠️ **Unity Catalog external tables** | ⭐ **First 32 columns** defined in the schema |
| ⭐ **Managed tables** | ⭐ **Predictive optimization selects columns — no 32-column restriction** |

⭐⭐ **This is a concrete, measurable reason to prefer managed tables** on wide schemas. On a 60-column external table, a filter on column 45 skips nothing — every file gets read, and nothing warns you.

> [`../../de-associate/07-governance/01-managed-vs-external.md`](../../de-associate/07-governance/01-managed-vs-external.md)

### Overriding

| Property | Effect |
|---|---|
| **`delta.dataSkippingNumIndexedCols`** | Change **how many** leading columns get statistics |
| ⭐ **`delta.dataSkippingStatsColumns`** | Name **exactly which** columns (DBR 13.3+) |

```sql
ALTER TABLE t SET TBLPROPERTIES (
  'delta.dataSkippingStatsColumns' = 'order_date,region,customer_id'
);
```

⚠️ **Changes affect only future writes.** Existing files keep their old statistics until recomputed with **`ANALYZE TABLE`**.

⭐ **Naming columns beats raising the count.** Statistics have a cost; `dataSkippingStatsColumns` collects them exactly where filters actually land.

---

## ⚠️ Long strings

> "Long strings are **truncated** during statistics collection."

⭐ Truncated min/max values are **useless for skipping** — a wide range that matches everything. Long text columns are poor statistics candidates, and reordering the schema so a `post_text` column doesn't consume one of the 32 slots is a real optimization.

---

## Z-ORDER and clustering ⭐

Statistics tell the engine what's in each file. **Data layout** determines whether that's useful:

```
   Poor layout — every file spans the whole range
   file_001  min 2026-01-01  max 2026-12-31   ✅ read
   file_002  min 2026-01-01  max 2026-12-31   ✅ read      nothing skipped
   file_003  min 2026-01-01  max 2026-12-31   ✅ read

   Good layout — collocated
   file_001  min 2026-01-01  max 2026-01-31   ⏭
   file_002  min 2026-02-01  max 2026-02-28   ⏭
   file_003  min 2026-03-01  max 2026-03-31   ✅
```

⭐⭐ **Statistics without collocation skip nothing.** Both halves are required, which is why layout and statistics are one topic.

| Approach | Notes |
|---|---|
| **Z-ORDER** | ⚠️ **Not idempotent**; loses effectiveness with multiple columns; ⭐ **requires statistics on the Z-ORDER columns** |
| ⭐ **Liquid clustering** | Idempotent, up to 4 keys, keys changeable, `CLUSTER BY AUTO` |

> [`../10-data-modeling/02-clustering-vs-partitioning.md`](../10-data-modeling/02-clustering-vs-partitioning.md)

---

## Making it effective — checklist ⭐

1. ⭐ **Filter columns within the first 32** — or name them in `dataSkippingStatsColumns`
2. ⭐ **Prefer managed tables** — no column cap
3. ⚠️ **Keep long strings out of the statistics set**
4. ⭐ **Collocate with liquid clustering** on the filter columns
5. **`ANALYZE TABLE`** after changing statistics settings
6. ⭐ **Promote filtered fields out of JSON/maps** — statistics don't reach inside them

> Point 6: [`../../de-associate/02-ingestion/09-semi-structured.md`](../../de-associate/02-ingestion/09-semi-structured.md)

---

## Verifying ⭐

The **query profile** reports **files pruned vs. files read**. A query filtering on a partition-like column that still reads every file has a statistics or layout problem, not a compute problem.

⚠️ **Adding compute never fixes bad data skipping** — you just scan the same excess data faster.

> [`04-query-profile.md`](04-query-profile.md)

---

## 🔑 Remember

- ⭐ Delta collects **min/max, null counts, record counts** per file automatically
- ⭐⭐ **External tables: first 32 columns. Managed tables: predictive optimization picks, no cap** — a concrete reason to prefer managed
- ⭐ **`delta.dataSkippingStatsColumns`** names exact columns (DBR 13.3+); **`dataSkippingNumIndexedCols`** changes the count
- ⚠️ **Changes apply to future writes only** — `ANALYZE TABLE` to recompute
- ⚠️ **Long strings are truncated** and useless for skipping
- ⭐⭐ **Statistics without collocation skip nothing** — layout and statistics are one topic
- ⚠️ **Z-ORDER requires statistics on its columns**; liquid clustering is the better default
- ⭐ **Statistics don't reach inside JSON strings or maps** — promote filtered fields to columns
- ⭐ **Verify with the query profile: files pruned vs. read.** More compute never fixes bad skipping

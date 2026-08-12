# 10.2 — Liquid clustering vs. partitioning vs. Z-ORDER

> **Objectives:** "Simplify data layout decisions and optimize query performance using Liquid Clustering." 🔗 · "Identify the **benefits of using liquid Clustering over Partitioning and ZOrder**." ⭐

🔗 **Liquid clustering mechanics are unchanged from the Associate** → [`../../de-associate/06-troubleshooting/04-liquid-clustering.md`](../../de-associate/06-troubleshooting/04-liquid-clustering.md) (syntax, `CLUSTER BY AUTO`, the 4-key maximum, supported types, `OPTIMIZE … FULL`).

This file covers only the **comparison** the Professional objective adds.

---

## The three approaches ⭐⭐

| | **Partitioning** | **Z-ORDER** | ⭐ **Liquid clustering** |
|---|---|---|---|
| **Mechanism** | Physical directory layout | Collocates related data in files | Automatic key-based organisation |
| ⭐ **Keys changeable later** | ❌ **Requires full rewrite** | ⚠️ Re-run over all data | ⭐ **Yes, without rewriting data** |
| **High-cardinality keys** | ❌ Small-file explosion | ⚠️ Better | ⭐ **Yes** |
| **Data skew** | ❌ Uneven partitions | ⚠️ | ⭐ **Handles it** |
| **Concurrent writes** | ⚠️ Conflict-prone | ⚠️ | ⭐ **Supported** |
| ⭐ **Idempotent** | n/a | ❌ **Not idempotent** | ✅ |
| **Multiple columns** | Nested dirs, worsens fast | ⚠️ **Loses effectiveness** | ⭐ Up to **4 keys** |
| **Adapts to query patterns** | ❌ Static | ❌ Static | ⭐ **Yes** with `CLUSTER BY AUTO` |

⚠️ **All three are mutually exclusive** — liquid clustering is "incompatible with existing partitioning or Z-ORDER." A table uses one.

---

## The benefits the objective asks for ⭐

**Over partitioning:**

1. ⭐⭐ **Keys can be redefined without rewriting data.** Partition keys are permanent — getting them wrong means rebuilding the table. Clustering keys are a metadata change.
2. ⭐ **Handles high cardinality.** Partitioning on a high-cardinality column creates one directory per value — the small-file problem that sample Q3 is built around.
3. ⭐ **No "too granular / too coarse" bind.** Databricks lists "partition keys prove either too granular or too coarse" as a specific reason to switch.
4. ⭐ **Handles skew.** Partitions inherit whatever skew the key has; clustering doesn't.
5. **Concurrent writes** are supported rather than conflict-prone.

**Over Z-ORDER:**

1. ⭐⭐ **Idempotent.** "Z-ordering is *not idempotent*" — re-running it redoes work. Liquid clustering is incremental via `OPTIMIZE`.
2. ⭐ **Doesn't degrade with more columns.** Z-ORDER "loses effectiveness with multiple columns"; liquid clustering supports 4 keys properly.
3. ⭐ **Automatic key selection** with `CLUSTER BY AUTO` (DBR 15.4 LTS+), which adapts as query patterns shift.
4. **No manual scheduling** — predictive optimization runs `OPTIMIZE` for enabled tables.

---

## Choosing

```
Designing a NEW table?
   └─► ⭐ LIQUID CLUSTERING. Databricks recommends it for all new tables.

Existing PARTITIONED table performing badly?
   └─► ALTER TABLE … REPLACE PARTITIONED BY WITH CLUSTER BY   (DBR 18.1+)

Existing table using Z-ORDER?
   └─► Migrate — you gain idempotency and multi-column effectiveness

Genuinely need physical partitioning?
   └─► Rare. Regulatory data residency per partition, or an external
       consumer that reads the directory layout directly.
```

⚠️ **Watch for the legacy trap in scenarios.** A question describing a partitioned table with small-file problems is usually testing whether you reach for liquid clustering — not whether you can pick a better partition column.

---

## Statistics are the shared prerequisite ⭐

None of these work without statistics on the keys.

- Delta collects statistics on the ⭐ **first 32 columns** by default (external tables)
- ⚠️ **Z-ORDER specifically requires statistics on the columns used** — Z-ORDER on column 40 does nothing
- Managed tables use predictive optimization to choose columns, **without the 32-column cap**

> [`../06-cost-performance/02-data-skipping.md`](../06-cost-performance/02-data-skipping.md)

---

## 🔑 Remember

- ⚠️ **Partitioning, Z-ORDER and liquid clustering are mutually exclusive** — pick one
- ⭐⭐ **The headline benefit: clustering keys change without rewriting data; partition keys don't**
- ⭐ Liquid clustering handles **high cardinality, skew, and concurrent writes**; partitioning handles none of them well
- ⭐⭐ **Z-ORDER is NOT idempotent** and **loses effectiveness with multiple columns** — liquid clustering is and doesn't
- ⭐ **`CLUSTER BY AUTO`** (DBR 15.4 LTS+) picks and adapts keys from query patterns
- **Recommended for all new tables**
- Convert partitioned tables with **`ALTER TABLE … REPLACE PARTITIONED BY WITH CLUSTER BY`** (DBR 18.1+)
- ⚠️ **All layout strategies need statistics on the keys** — first **32 columns** by default; managed tables have no cap

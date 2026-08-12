# 6.1 — Deletion vectors ⭐

> **Objective:** "Understand delta optimization techniques, such as **deletion vectors** and liquid clustering."
>
> Source: [Deletion vectors](https://docs.databricks.com/aws/en/delta/deletion-vectors)

⚠️ **Not mentioned anywhere in the Associate.**

---

## The problem they solve ⭐

Without deletion vectors, deleting **one row** means **rewriting the entire Parquet file** containing it. Delete a thousand scattered rows and you rewrite a thousand files.

> Deletion vectors "mark rows as modified **in metadata** instead, and reads apply the deletion vector entries **at query time** to resolve the current table state."

```
   WITHOUT deletion vectors        WITH deletion vectors
   ────────────────────────        ─────────────────────
   DELETE 1 row                    DELETE 1 row
        │                               │
        ▼                               ▼
   rewrite the WHOLE file          write a small DV marking
   (expensive)                     row N as deleted (cheap)
                                        │
                                        ▼
                                   reads apply the DV
                                   at query time
```

⭐ **A soft delete:** data is logically modified without physically rewriting files until a later optimization step.

---

## Enabling

```sql
-- Delta
CREATE TABLE t TBLPROPERTIES ('delta.enableDeletionVectors' = true);
ALTER TABLE t SET TBLPROPERTIES ('delta.enableDeletionVectors' = true);

-- Iceberg
CREATE TABLE t TBLPROPERTIES ('iceberg.enableDeletionVectors' = true);
```

⭐ **Apache Iceberg v3 tables include deletion vectors by default.** For Delta it's an explicit property (or a workspace setting).

---

## Which operations benefit ⭐

**`DELETE` · `UPDATE` · `MERGE`** — the three that would otherwise rewrite files.

⭐ **`MERGE` is where this pays most.** A CDC merge touching a small percentage of rows across many files is the worst case for rewrite-on-modify, and the best case for deletion vectors.

---

## Runtime requirements ⭐

**Writing:**

| Runtime | Support |
|---|---|
| ⭐ **DBR with Photon** | **12.2 LTS+ — all operations** |
| DBR without Photon | **12.2 LTS** `DELETE` · **14.1+** `UPDATE` · **14.3 LTS** `MERGE` |
| OSS Delta Lake | 2.4.0+ `DELETE` · 3.0.0+ `UPDATE` |

**Reading:** DBR **12.2 LTS+**, OSS Delta **2.3.0+**

⭐ **Photon gets full support at 12.2 LTS; without Photon, `MERGE` waits until 14.3 LTS.** That staggering is a testable detail.

⚠️ **Readers matter as much as writers.** An older client reading a deletion-vector table won't understand the DVs — check consumers before enabling.

---

## `REORG TABLE APPLY (PURGE)` ⭐

Soft deletes have to become hard deletes eventually:

```sql
REORG TABLE my_table APPLY (PURGE);
```

> "This command **rewrites all data files containing records with deletion vector changes**."

⭐ For large tables, set **`spark.databricks.delta.reorg.purgeMode`** to **`rows`** — it scans only files containing soft-deleted rows rather than all of them.

### ⚠️ Why this matters for compliance

⭐⭐ **A row hidden by a deletion vector is still physically present in the Parquet file.** For GDPR "right to be forgotten", `DELETE` alone is **not sufficient** — the data remains on disk until the file is rewritten.

The full sequence:

```
DELETE                          → row hidden by a deletion vector
REORG TABLE APPLY (PURGE)       → files rewritten without the row
VACUUM                          → old files removed from storage
```

> [`../07-security-compliance/03-purging-retention.md`](../07-security-compliance/03-purging-retention.md)

---

## Interaction with Photon and predictive optimization

> "Photon uses deletion vectors to accelerate `DELETE`, `MERGE`, and `UPDATE` operations" when predictive I/O updates are enabled.

⭐ Deletion vectors are also **predictive I/O's write-side mechanism** — which is why Photon + predictive I/O + deletion vectors are usually discussed together. On managed tables, predictive optimization handles the follow-up maintenance.

> [`../../de-associate/06-troubleshooting/05-predictive-optimization.md`](../../de-associate/06-troubleshooting/05-predictive-optimization.md)

---

## The trade-off ⚠️

| Gain | Cost |
|---|---|
| ⭐ **Far cheaper `DELETE`/`UPDATE`/`MERGE`** | ⚠️ **Reads must apply DVs at query time** |
| No file rewrite on modify | ⚠️ Accumulated DVs degrade read performance |
| | ⚠️ **Deleted data physically remains** until purged |

⭐ **Deletion vectors move cost from write time to read time.** That's the right trade for write-heavy tables, and it's why `OPTIMIZE`/`REORG` still matter — they reclaim the read-side cost.

---

## 🔑 Remember

- ⭐⭐ **Mark rows as deleted in metadata instead of rewriting the Parquet file**; reads apply DVs **at query time**
- Enable with **`delta.enableDeletionVectors`**; ⭐ **Iceberg v3 has them by default**
- Benefit **`DELETE`, `UPDATE`, `MERGE`** — ⭐ **`MERGE` most of all**
- ⭐ **With Photon: 12.2 LTS for everything. Without: `MERGE` needs 14.3 LTS**
- Reading requires **DBR 12.2 LTS+** — ⚠️ **check your consumers**
- ⭐ **`REORG TABLE … APPLY (PURGE)`** rewrites files to apply soft deletes; **`purgeMode = rows`** for large tables
- ⚠️⭐⭐ **A deletion-vector row is still physically present** — `DELETE` alone doesn't satisfy GDPR. Need `DELETE` → `REORG … PURGE` → `VACUUM`
- ⭐ **Photon uses DVs to accelerate these operations** under predictive I/O
- ⭐ The trade: **cheaper writes, more read-time work**

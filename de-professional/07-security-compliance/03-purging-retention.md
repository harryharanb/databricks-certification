# 7.3 — Data purging and retention ⭐⭐

> **Objective:** "Develop a **data purging solution** ensuring compliance with **data retention policies**."
>
> Source: [GDPR and CCPA compliance with Delta](https://docs.databricks.com/aws/en/security/privacy/gdpr-delta)

⚠️ **Entirely new**, and the most consequential topic in §7 — because **`DELETE` alone does not delete**.

---

## ⭐⭐ Delete vs. obfuscate

> "The **safest option is complete erasure** because, in practice, eliminating the risk of reidentification often requires a **complete deletion of PII data**."

Masking, hashing and generalization reduce risk. **Only deletion removes the obligation.**

---

## ⚠️⭐⭐ Why `DELETE` isn't enough

Three separate things keep deleted data alive:

```
   DELETE FROM t WHERE user_id = 123
        │
        ├─ 1. Deletion vector marks the row hidden…
        │     ⚠️ but it is STILL IN THE PARQUET FILE
        │
        ├─ 2. Delta retains table HISTORY (30 days by default)
        │     ⚠️ time travel can still read the row
        │
        └─ 3. Old data files remain in CLOUD STORAGE
              ⚠️ until VACUUM removes them
```

⭐⭐ **The complete sequence:**

```sql
-- 1. logical delete
DELETE FROM main.bronze.users WHERE user_id IN (SELECT user_id FROM gdpr_control_table);

-- 2. rewrite files to physically apply deletion vectors
REORG TABLE main.bronze.users APPLY (PURGE);

-- 3. remove the old files from cloud storage
VACUUM main.bronze.users;
```

⚠️ **Skip step 2 and the data is still in the Parquet files. Skip step 3 and it's still in cloud storage.** A compliance process that stops at `DELETE` has not deleted anything.

> Deletion vectors: [`../06-cost-performance/01-deletion-vectors.md`](../06-cost-performance/01-deletion-vectors.md)

---

## Retention mechanics ⭐

| Phase | Behaviour |
|---|---|
| **Default retention** | ⭐ Delta "retains table history and makes it available for point-in-time queries and rollbacks" — **30 days by default** |
| **`VACUUM`** | "Removes data files that are **no longer referenced** by a Delta table and are **older than a specified retention threshold**" |
| ⭐ **After `VACUUM`** | **Time travel reduces to 7 days** (configurable) and historical versions are expunged from storage |

⚠️ **Time travel is a compliance liability as well as a feature.** Every version that can be queried is a version that still contains the data you were asked to erase.

---

## The control-table pattern ⭐⭐

> "You have a control table called **`gdpr_control_table`** which contains a `user_id` column. You **insert a record into this table for every user who has requested the 'right to be forgotten'**."

```sql
CREATE TABLE main.compliance.gdpr_control_table (
  user_id       BIGINT,
  requested_at  TIMESTAMP,
  processed_at  TIMESTAMP
);

MERGE INTO main.bronze.users AS t
USING main.compliance.gdpr_control_table AS c
  ON t.user_id = c.user_id
WHEN MATCHED THEN DELETE;
```

⭐ **Why a control table rather than ad hoc deletes:** it's **auditable** (you can prove the request was honoured and when), **repeatable** across every table holding the identifier, and **schedulable** as a job.

---

## ⭐⭐ Bronze first, then propagate

> "Databricks recommends starting GDPR and CCPA compliance by **deleting data in the bronze layer first**, driven by a scheduled job that queries a table of deletion requests. After data is deleted from the bronze layer, changes can be **propagated to silver and gold layers**."

```
   gdpr_control_table
        │
        ▼
   BRONZE   ← delete here FIRST
        │
        ├──► SILVER   ← propagate
        │
        └──► GOLD     ← propagate
```

⭐ **Bronze first because it's the source of truth.** Delete downstream first and the next reprocessing from bronze reinstates the record.

⚠️ **This is the one thing that legitimately breaks bronze's append-only property** — and it's why quarantine and reprocessing designs need to account for compliance deletion.

> [`../02-ingestion/01-append-only-pipelines.md`](../02-ingestion/01-append-only-pipelines.md)

---

## ⚠️ Propagation by object type ⭐

| Downstream object | Behaviour on source deletion |
|---|---|
| ⭐ **Materialized view** | ⭐ **Handles it automatically** — no manual intervention |
| ⚠️ **Streaming table** | ⚠️ **Requires explicit handling** — either delete manually **plus** `skipChangeCommits`, or a **full refresh** (⚠️ with data-loss risk) |

⭐⭐ **This asymmetry is the practical heart of the objective.** Materialized views recompute and the deletion propagates for free. Streaming tables are append-only by design — they have no mechanism to un-append, so you either delete from them directly or rebuild.

---

## Automating it ⭐

| Element | Implementation |
|---|---|
| **Trigger** | Scheduled job querying the control table |
| **Scope** | Every table containing the identifier — ⭐ use **UC lineage** to find them |
| **Order** | ⭐ **Bronze → silver → gold** |
| **Physical purge** | `REORG … APPLY (PURGE)` then `VACUUM` |
| ⭐ **Maintenance** | **Predictive optimization** "intelligently maintains tables based on usage patterns rather than manual VACUUM scheduling" |
| **Audit** | Stamp `processed_at`; verify via `system.access.audit` |

⭐ Finding every affected table is a real problem — **`system.access.table_lineage` and `column_lineage`** answer "where did this column go?" → [`../05-monitoring-alerting/01-system-tables.md`](../05-monitoring-alerting/01-system-tables.md)

---

## 🔑 Remember

- ⭐⭐ **"The safest option is complete erasure"** — masking reduces risk, deletion removes obligation
- ⚠️⭐⭐ **`DELETE` alone does not delete.** Full sequence: **`DELETE` → `REORG … APPLY (PURGE)` → `VACUUM`**
- ⭐ **Delta retains history for 30 days by default**; after `VACUUM`, time travel drops to **7 days**
- ⚠️ **Time travel is a compliance liability** — every readable version still holds the data
- ⭐⭐ **Control-table pattern** — `gdpr_control_table`, one row per request; auditable, repeatable, schedulable
- ⭐⭐ **Delete from BRONZE first, then propagate** — otherwise reprocessing reinstates the record
- ⭐⭐ **Materialized views propagate deletions automatically; streaming tables need `skipChangeCommits` or a full refresh**
- ⭐ Use **UC lineage** to find every table holding the identifier
- **Predictive optimization** handles maintenance instead of scheduled `VACUUM`

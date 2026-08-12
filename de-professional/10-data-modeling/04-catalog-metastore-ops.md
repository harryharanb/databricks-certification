# 10.4 — Catalog & metastore operations, and ACID behaviour

> **Objective** *(from sample question 1)*: "Understand Delta Lake's **catalog-metastore operations** and **ACID compliance behavior**."

⚠️ **This objective appears only in the sample questions, not in the section outline.** The outline is not the complete syllabus.

🔗 Delta's ACID fundamentals — transaction log, optimistic concurrency, snapshot vs. write-serializable isolation — are unchanged → [`../../de-associate/01-platform/03-delta-lake.md`](../../de-associate/01-platform/03-delta-lake.md).

This file covers what the Professional adds: **which operations touch the metastore, which touch the transaction log, and which touch data files.**

---

## Three layers, three kinds of operation ⭐⭐

```
   METASTORE          Unity Catalog: names, references, privileges
        │
        ▼
   TRANSACTION LOG    _delta_log: versions, commits, file lists
        │
        ▼
   DATA FILES         Parquet in object storage
```

⭐ **The key insight: an operation may touch only one of these.** Assuming every DDL statement rewrites data is the mistake sample Q1 is built to catch.

| Operation | Metastore | Transaction log | Data files |
|---|---|---|---|
| ⭐ **`ALTER TABLE … RENAME TO`** | ⭐ **Updated** | ❌ | ❌ |
| `COMMENT ON` / `ALTER … SET TBLPROPERTIES` | Updated | ✅ | ❌ |
| `INSERT` / `UPDATE` / `DELETE` / `MERGE` | ❌ | ✅ | ✅ (or DVs) |
| `OPTIMIZE` | ❌ | ✅ | ✅ rewritten |
| `VACUUM` | ❌ | ❌ | ⚠️ **deleted** |
| `DROP TABLE` (managed) | Removed | — | Deleted after recovery period |
| `DROP TABLE` (external) | Removed | ❌ | ⭐ **Left in place** |
| `CREATE TABLE … SHALLOW CLONE` | Created | ✅ new log | ❌ **references source's** |
| `CREATE TABLE … DEEP CLONE` | Created | ✅ new log | ✅ copied |

---

## ⚠️ Sample question 1 `[OFFICIAL]`

> *A Delta table was created with:*
> ```sql
> CREATE TABLE prod.sales_by_stor USING DELTA LOCATION "/mnt/prod/sales_by_store"
> ```
> *Realising the name had a typo, this was executed:*
> ```sql
> ALTER TABLE prod.sales_by_stor RENAME TO prod.sales_by_store
> ```
> **Which result occurs?**
>
> ⭐ **Answer: D — the table reference in the metastore is updated.**

Why the others fail:

| Option | Why it's wrong |
|---|---|
| **A** — all files and metadata dropped and recreated in one ACID transaction | ⚠️ **No data movement at all.** A rename is a catalog operation |
| **B** — the name change is recorded in the Delta transaction log | ⚠️ The transaction log tracks **data** versions, not the table's catalog name. The name isn't in `_delta_log` |
| **C** — a new Delta transaction log is created | ⚠️ The existing log is untouched — it lives at the `LOCATION`, which didn't change |

> ⭐⭐ **The generalisable point: the table NAME lives in the metastore; the table DATA and its history live at the LOCATION.** Renaming changes one and not the other. That's also why renaming an external table is instant regardless of size.

---

## Consequences worth knowing ⭐

**A rename doesn't break the data — but it can break references.** Jobs, views and pipelines referencing the old name fail immediately; nothing in the data layer knows anything happened.

**External table location is immutable in practice.** `RENAME` changes the name; it does not move files. To change where data lives you create a new table and copy.

⭐ **This is why `DROP` behaves differently for managed vs. external tables.** For managed tables UC owns both layers, so dropping removes both (after the recovery period). For external tables UC owns only the metastore entry, so dropping removes only that.

> [`../../de-associate/07-governance/01-managed-vs-external.md`](../../de-associate/07-governance/01-managed-vs-external.md)

---

## ACID scope ⭐

| Scope | Atomic? |
|---|---|
| A single SQL statement | ⭐ **Yes** — each is its own transaction |
| `BEGIN ATOMIC … END` across tables | ⭐ **Yes** — all succeed or all roll back |
| ⚠️ **Tasks in a multi-task job** | ⚠️ **NO** — see below |

### ⚠️ Sample question 9 `[OFFICIAL]`

> *A job has three notebook tasks. A has no dependencies; B and C each depend on A. A and B succeed; **C fails**.*
>
> ⭐ **Answer: A — all logic in A and B completed successfully; some operations in task C may have completed successfully.**

Why the others fail: options B, C and D all assume **a job-wide transaction that rolls back on failure**. There isn't one.

> ⭐⭐ **There is NO cross-task transaction.** Each task commits independently. A failed task does not roll back its siblings, and may itself have partially committed.
>
> This is exactly why job tasks must be **idempotent** — prefer `overwrite`/`MERGE` over `append`, because a repair re-runs the task from the beginning. See [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md).

---

## 🔑 Remember

- ⭐⭐ **Three layers: metastore (names) · transaction log (versions) · data files.** Operations may touch only one
- ⭐⭐ **`RENAME TO` updates ONLY the metastore reference** — no file movement, no transaction log entry, no new log (sample Q1)
- The table **name** lives in the metastore; the **data and history** live at the `LOCATION`
- ⭐ Renaming is **instant regardless of table size** — and **breaks every reference to the old name**
- **`VACUUM`** touches data files but **not** the transaction log
- ⭐ **`DROP`**: managed removes both layers; external removes **only the metastore entry**
- One SQL statement = one transaction; group with **`BEGIN ATOMIC … END`**
- ⚠️⭐⭐ **NO cross-task transaction in a job** — a failed task doesn't roll back siblings, and may have partially committed (sample Q9)
- That's why tasks must be **idempotent**

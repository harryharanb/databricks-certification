# 1.3 — Delta Lake & ACID Guarantees

> **Objective:** Understand the core components of the Databricks Data Intelligence Platform, such as its architecture, **Delta Lake**, and Unity Catalog.
>
> Sources: [Delta Lake](https://docs.databricks.com/aws/en/delta/) · [ACID guarantees](https://docs.databricks.com/aws/en/lakehouse/acid)

---

## What Delta Lake is

"The **optimized storage layer** that provides the foundation for tables in a lakehouse on Databricks."

- **Open source** software
- **Parquet data files + a file-based transaction log**
- Fully compatible with **Apache Spark APIs**
- Databricks developed the original protocol and remains active in the open-source project

### It is the default table format

**Unless specified otherwise, every table created on Databricks automatically uses Delta Lake.**

---

## Key features

| Feature | What to know |
|---|---|
| **ACID transactions** | Guaranteed by the transaction log, protecting integrity even during **concurrent access** |
| **Time travel & versioning** | Every write generates a **new table version**, accessible through the log; query historical states |
| **Schema enforcement** | Validates data **on write** — rejects data that doesn't match |
| **Schema evolution** | Update table structure **without rewriting existing data** |
| **OPTIMIZE** | **Compacts small data files** → better query performance |
| **VACUUM** | **Removes obsolete files** → reduces storage cost |
| **Liquid clustering** | Simplifies data layout and improves query performance **without traditional partitioning** |

---

## The transaction log

### How a write works

1. During a transaction, **data files are written to the table directory**
2. On completion, **a new entry is committed to the transaction log** containing paths to all written files
3. "Each commit **increments the table version** and makes new data files **visible to read operations**"

### When a transaction fails

Files that were written remain **untracked** — they are never referenced by the log, so they **won't corrupt table state**. The **`VACUUM`** operation removes these orphaned files later.

> This is the key insight: *visibility comes from the log, not from the presence of files.* Data isn't "in" the table until the commit lands.

### Open protocol

The log is "a well-defined **open protocol** that can be used by **any system** to read the log" — enabling transparent access to table history and modifications.

---

## ACID, defined

| Property | Docs definition |
|---|---|
| **Atomicity** | "All transactions either succeed or fail completely" |
| **Consistency** | Data state is observed correctly by simultaneous operations |
| **Isolation** | Concurrent operations are managed to prevent conflicts |
| **Durability** | "Committed changes are permanent" |

### Transaction scope

- **By default, each SQL statement is its own independent atomic transaction**
- Multiple statements across **different tables** can be grouped into a single atomic transaction using:

```sql
BEGIN ATOMIC
  ...
END;
```

All changes succeed or roll back together.

---

## Optimistic concurrency control

Databricks uses **optimistic concurrency**, **not locking** — which means **deadlocks are impossible**.

A write proceeds in three stages:

| Stage | What happens |
|---|---|
| **1. Read** | Identify files needing modification — ⚠️ **append-only writes skip this step** |
| **2. Write** | Stage data files to the table directory |
| **3. Validate and commit** | Check for conflicts; commit succeeds if none exist |

## Isolation levels

> "Databricks provides **snapshot isolation on reads** and **write-serializable isolation on writes**."

This combination enables high throughput while maintaining consistency for concurrent write operations.

---

## 🔑 Remember

- Delta Lake = **Parquet files + transaction log**, and it is the **default format for every table**
- The log is an **open protocol** — any system can read it
- **Each commit increments the table version** and makes files visible
- **Failed transactions leave untracked files** → harmless → cleaned by **VACUUM**
- **OPTIMIZE compacts** small files · **VACUUM deletes** obsolete files
- **Liquid clustering replaces traditional partitioning**
- **Schema enforcement = validate on write** · **schema evolution = change structure without rewriting data**
- **Optimistic concurrency, no locks → no deadlocks**
- Write stages: **Read → Write → Validate & commit**; **append-only skips Read**
- **Snapshot isolation on reads, write-serializable on writes** ← memorize this exact pairing
- Default: **one SQL statement = one atomic transaction**; group with **`BEGIN ATOMIC ... END;`**

### Exam framing you'll actually see

> *"Need rapid iteration with reliable rollbacks after bad ingests, audit trails for compliance, and a single source of truth for both AI and BI."*
> → **Delta Lake ACID transactions and time travel, governed by Unity Catalog.**
> *(This is an actual keyed answer from the official sample questions.)*

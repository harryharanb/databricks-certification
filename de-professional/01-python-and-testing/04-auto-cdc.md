# 1.4 — AUTO CDC ⭐⭐

> **Objective:** "Use **AUTO CDC APIs** (formerly `APPLY CHANGES`) to simplify CDC in Lakeflow Spark Declarative Pipelines."
>
> Source: [AUTO CDC](https://docs.databricks.com/aws/en/ldp/cdc)

⚠️ **Renamed:** `APPLY CHANGES` → **`AUTO CDC`**. Both names appear in older material.

The Associate has no equivalent. It teaches materialized views and streaming tables — **neither of which has any concept of a key.** AUTO CDC is the piece that does.

---

## What it solves

> Automates "the complexity of computing **slowly changing dimensions (SCD) Type 1 and Type 2**" from either a **CDC feed** or **database snapshots**.

Without it, keeping a dimension current means hand-writing a `MERGE` with window functions to pick the latest row per key, plus your own handling of out-of-order events and deletes. AUTO CDC makes that declarative.

---

## Two APIs ⭐

| API | Input | Languages |
|---|---|---|
| ⭐ **`AUTO CDC`** | A **change data feed** (insert/update/delete events) | **SQL and Python** |
| ⭐ **`AUTO CDC FROM SNAPSHOT`** | **Sequential snapshots**, compared to derive changes | ⚠️ **Python only** |

⭐ **The Python-only restriction on `FROM SNAPSHOT` is a testable detail.** Use it when the source gives you full dumps rather than a change stream.

---

## Syntax ⭐

⚠️ **`AUTO CDC INTO` is never a standalone statement — it must be the body of a `CREATE FLOW ... AS` statement**, against a target created empty first:

```sql
CREATE OR REFRESH STREAMING TABLE dim_customer;

CREATE FLOW dim_customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes)
KEYS (customer_id)
APPLY AS DELETE WHEN operation = 'DELETE'
SEQUENCE BY updated_at
STORED AS SCD TYPE 2;
```

⚠️ **Clause order is fixed, not stylistic** — per the SQL grammar reference (`ldp-sql-ref-apply-changes-into`): `KEYS` → `[IGNORE NULL UPDATES]` → `[APPLY AS DELETE WHEN]` / `[APPLY AS TRUNCATE WHEN]` → `SEQUENCE BY` → `[COLUMNS]` → `[STORED AS]` → `[TRACK HISTORY ON]`. **`APPLY AS DELETE WHEN` comes *before* `SEQUENCE BY`**, not after — reversing them is a real parse error, not just an unconventional read.

```python
from pyspark import pipelines as dp

dp.create_auto_cdc_flow(
    target             = "dim_customer",
    source             = "customer_changes",
    keys               = ["customer_id"],
    sequence_by        = col("updated_at"),
    apply_as_deletes   = expr("operation = 'DELETE'"),
    stored_as_scd_type = 2,
)
```

### The clauses, in required order

| Order | Clause | Purpose |
|---|---|---|
| 1 | ⭐ **`KEYS`** | Which columns **identify a unique record**. The business key |
| 2 | **`APPLY AS DELETE WHEN`** | Condition marking a record for **deletion** based on the source operation — ⚠️ **must precede `SEQUENCE BY`** |
| 3 | ⭐ **`SEQUENCE BY`** | **Orders changes chronologically.** Multiple columns via `SEQUENCE BY STRUCT(ts_col, id_col)` |
| 4 | ⭐ **`STORED AS SCD TYPE 1 \| 2`** | Overwrite vs. version |

---

## SCD Type 1 vs. Type 2 ⭐

| | **Type 1** | **Type 2** |
|---|---|---|
| Behaviour | ⭐ **Overwrites** previous values | ⭐ **Preserves complete history** |
| History | None | Every version retained |
| Extra columns | — | ⭐ **`__START_AT`** and **`__END_AT`** |
| Row count | One per key | One per key **per version** |

⭐ **The auto-generated columns:**

| Column | Meaning |
|---|---|
| **`__START_AT`** | The sequence value where this version became current |
| ⭐ **`__END_AT`** | Where it stopped being current — ⭐ **`NULL` for the active row** |

```sql
-- current rows only
SELECT * FROM dim_customer WHERE __END_AT IS NULL;

-- state as of a point in time
SELECT * FROM dim_customer
WHERE '2026-03-01' >= __START_AT
  AND ('2026-03-01' < __END_AT OR __END_AT IS NULL);
```

⚠️ **Joining a fact to an SCD 2 dimension on the key alone returns every version.** You must also bound by the validity range — see [`../10-data-modeling/03-dimensional-modeling.md`](../10-data-modeling/03-dimensional-modeling.md).

---

## ⭐ Why `SEQUENCE BY` matters

CDC feeds **arrive out of order**. Network retries, partition rebalances, and parallel readers all reorder events.

Without an explicit sequencing column, "latest" means "whatever landed last" — which is wrong, and wrong in a way that's hard to detect. `SEQUENCE BY` makes the ordering explicit and correct regardless of arrival order.

⚠️ **Sequencing columns must be sortable and contain no `NULL` values.**

---

## Requirements and limitations ⚠️

| | |
|---|---|
| **Compute** | ⭐ **Serverless Lakeflow pipelines, or Pro/Advanced editions** |
| **Sequencing column** | ⭐ **Sortable, no NULLs** |
| `AUTO CDC FROM SNAPSHOT` | ⚠️ **Python only** |
| ⭐ **Downstream reads** | ⚠️ **AUTO CDC targets cannot be streamed from directly** — downstream must read their **change feeds** instead |
| Expectations | ⚠️ **`AUTO CDC FROM SNAPSHOT` is incompatible with expectations** |

> ⭐⭐ **The "cannot stream directly from an AUTO CDC target" limitation is the most consequential.** A naive medallion design — CDC into silver, then stream silver into gold — doesn't work. Downstream consumers read the target's **change data feed**, which is why CDF matters here → [`../06-cost-performance/03-change-data-feed.md`](../06-cost-performance/03-change-data-feed.md).

**Bitemporal tracking** is in beta.

---

## AUTO CDC vs. doing it by hand

| | Hand-rolled `MERGE` / window function | ⭐ **AUTO CDC** |
|---|---|---|
| Key handling | You write it | ⭐ **`KEYS`** |
| Out-of-order events | You handle it | ⭐ **`SEQUENCE BY`** |
| Deletes | You handle it | ⭐ **`APPLY AS DELETE WHEN`** |
| SCD 2 validity ranges | You maintain them | ⭐ **Automatic `__START_AT`/`__END_AT`** |
| Incremental | You engineer it | Built in |
| Requires | Anything | ⚠️ **A Lakeflow pipeline** |

⭐ A materialized view with `QUALIFY row_number()` *can* produce SCD-1 semantics, but has no concept of a key and often falls back to full recompute → [`../../deep-dives/01-mv-incremental-refresh.md`](../../deep-dives/01-mv-incremental-refresh.md).

---

## 🔑 Remember

- ⭐ **`AUTO CDC` = formerly `APPLY CHANGES`**; automates **SCD Type 1 and Type 2**
- Two APIs: **`AUTO CDC`** (change feed, **SQL + Python**) and ⭐ **`AUTO CDC FROM SNAPSHOT`** (⚠️ **Python only**)
- ⚠️⭐ **`AUTO CDC INTO` is not a standalone statement** — it's always the body of `CREATE FLOW <name> AS ...`, against a target created empty with `CREATE OR REFRESH STREAMING TABLE` first
- Clauses, **in required order**: ⭐ **`KEYS`** → **`APPLY AS DELETE WHEN`** → ⭐ **`SEQUENCE BY`** → **`STORED AS SCD TYPE 1|2`** — ⚠️ reversing `APPLY AS DELETE WHEN` and `SEQUENCE BY` is a parse error, not a style choice
- ⭐ **Type 1 overwrites; Type 2 versions** and adds **`__START_AT` / `__END_AT`**
- ⭐ **`__END_AT IS NULL` identifies the current row**
- ⭐ **`SEQUENCE BY` handles out-of-order CDC events** — without it "latest" is just "last arrived"
- ⚠️ Sequencing columns must be **sortable with no NULLs**
- Requires ⭐ **serverless pipelines or Pro/Advanced**
- ⚠️⭐⭐ **You cannot stream directly from an AUTO CDC target** — downstream reads its **change feed**
- ⚠️ **`AUTO CDC FROM SNAPSHOT` is incompatible with expectations**

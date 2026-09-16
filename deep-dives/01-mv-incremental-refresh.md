# Materialized view incremental refresh — how it actually works

> ### 📎 Not required for the exam
>
> Domain 3 Objective 6 asks you to understand the **difference between** gold-layer
> objects and **how to build** them — not the internals of the refresh engine.
>
> Everything you need for the exam is already in
> [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md):
> **row tracking is required for incremental refresh**, MVs support **no identity or
> surrogate keys**, and there is **no time travel**. This page explains *why*.
>
> Read it for real work. Don't let it eat study time in a 22%-weighted domain.

**Extends:** [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md) · related: [`../de-associate/03-transformation/08-data-quality.md`](../de-associate/03-transformation/08-data-quality.md) (informational constraints), [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md) (streaming tables), [`../lakehouse/`](../lakehouse/) (working code)

---

The question this answers: *the MV definition is just a `SELECT` with no primary key — so how does `TRIGGER ON UPDATE` know what changed?*

---

## 1. Change detection: row tracking, not your keys ⭐

**The MV never uses your logical keys.** Change detection happens one level down, on the *source* Delta tables, via **row tracking** (DBR 14.1+; automatic for Apache Iceberg v3, explicit for Delta):

| Metadata field | What it does |
|---|---|
| **`_metadata.row_id`** | "The unique identifier of the row" — ⭐ **remains constant when modified via `MERGE` or `UPDATE`** |
| **`_metadata.row_commit_version`** | "The Delta log or table version at which the row was last inserted or updated" — changes with each modification |

That pairing is what lets the engine diff two versions of a source table and say *these specific rows are new or changed* — with no help from your schema.

This is exactly why the docs list row tracking as a prerequisite: **"some incremental refresh operations require row-tracking to be enabled on the queried data sources."**

```sql
-- On an existing source table
ALTER TABLE src SET TBLPROPERTIES (delta.enableRowTracking = true);

-- At creation
CREATE TABLE src TBLPROPERTIES (delta.enableRowTracking = true) AS SELECT ...;
```

Databricks recommends enabling **all three** on sources: **deletion vectors · row tracking · change data feed**.

⚠️ Row tracking is a Delta Lake feature only — it does not exist for non-Delta sources, which is one reason those force full recompute.

## 2. Enzyme and the cost model

The engine is called **Enzyme**. Incremental refresh is **not guaranteed**: Enzyme "selects the update strategy and determines whether to perform an incremental or full refresh based on its **internal cost model**."

It chooses **full recompute** when changes are large — particularly deletes and updates — or when a full pass is simply cheaper.

### What can be maintained incrementally ⭐

| ✅ Supports incremental refresh | ❌ Forces full recompute |
|---|---|
| `GROUP BY` aggregations | `WITH RECURSIVE` (recursive CTEs) |
| `UNION ALL` | **Non-deterministic functions** (`RANDOM()`, `CURRENT_DATE()`) — except time functions in `WHERE` |
| `WHERE` and `HAVING` filters | ⭐ **`SUM`/`AVG` on `FLOAT`/`DOUBLE`** (floating-point aggregation) |
| `INNER`, `LEFT`, `RIGHT`, `FULL OUTER JOIN` | **UDFs whose behaviour changed** |
| **Window functions** (`OVER`) | Unsupported sources: **volumes, external locations, foreign Iceberg tables** |
| Common table expressions (`WITH`) | |

> ⭐ The floating-point one is a genuine trap: `sum(amount)` where `amount` is `DOUBLE` **cannot** be incrementally maintained (floating-point addition isn't associative, so incremental sums would drift). Use `DECIMAL` for money — which the silver-layer casting in `../de-associate/03-transformation/01-cleaning-silver.md` already does.

To check what actually happened, inspect the pipeline **event log** for the refresh — incremental operations appear as plan nodes such as `GROUP_AGGREGATE`.

## 3. How results are written back ⚠️

**Databricks does not publicly document this.** Neither the incremental-refresh reference nor the Enzyme engineering blog states whether the write is a `MERGE`, a partition overwrite, or something else — it's treated as an implementation detail.

What you *can* rely on is the **contract**:

> **The materialized view always equals what a full recompute of its query would produce.**

Everything else follows from that. For a `GROUP BY`, only the affected groups are recomputed and replaced — the docs' own example updates *three rows instead of an entire report*.

The MV is backed by a real Unity Catalog **managed Delta table**, so it has file-level versions — but ⚠️ **time travel is not supported**, and ⚠️ **you cannot read change data feed from an MV**. Don't try to reason about its internal history.

## 4. Duplicates and logical keys ⭐

**An MV will not *introduce* duplicates — and will not *remove* them either.**

Because the MV is a deterministic function of its query, and incremental refresh preserves equivalence with full recompute:

- If a full recompute would produce **3 rows** for `customer_id = 'C001'`, the MV holds **3 rows**.
- Incremental refresh cannot drift into extra copies — that would break equivalence.
- Nothing deduplicates on your behalf.

There is **no uniqueness enforcement anywhere in this path**:

| Mechanism | Reality |
|---|---|
| `PRIMARY KEY` / `UNIQUE` constraints | ⭐ **Informational only — NOT enforced** (see `../de-associate/03-transformation/08-data-quality.md`) |
| Identity columns / surrogate keys on MVs | ⚠️ **Unsupported** |
| MV refresh logic | Has **no concept of a key at all** |

So one-row-per-key must be **in the query**:

```sql
CREATE OR REPLACE MATERIALIZED VIEW customer_current AS
SELECT * FROM silver_customers
QUALIFY row_number() OVER (PARTITION BY customer_id ORDER BY updated_at DESC) = 1;
```

## 5. MVs as SCD Type 1: possible, but the wrong tool ⭐

The query above **does** give SCD Type 1 semantics — one current row per key, kept up to date. Window functions are on the incrementally-maintainable list, so it may even avoid full recomputes.

⚠️ **But** a top-1-per-partition ranking is precisely where a single changed row can flip which row wins, so expect Enzyme's cost model to fall back to full recompute often.

### The purpose-built alternative: `AUTO CDC`

`AUTO CDC` (formerly `APPLY CHANGES INTO`) exists to "automate the complexity of computing **slowly changing dimensions (SCD) Type 1 and Type 2** from either a CDC feed or database snapshots."

```sql
CREATE OR REFRESH STREAMING TABLE target_table;

CREATE FLOW target_table_cdc AS AUTO CDC INTO target_table
FROM stream(source)
KEYS (customer_id)          -- ⭐ an explicit logical key — what MVs lack
SEQUENCE BY updated_at      -- ⭐ handles out-of-order events
STORED AS SCD TYPE 1        -- or SCD TYPE 2 for full history
```

⚠️ `AUTO CDC INTO` is never standalone — always the body of `CREATE FLOW <name> AS ...` against an empty target. See [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md).

```python
dp.create_auto_cdc_flow(
  target = "target_table",
  source = "source",
  keys = ["customer_id"],
  sequence_by = col("updated_at"),
  stored_as_scd_type = 1)
```

### Side by side ⭐

| | **Materialized view** | **`AUTO CDC`** |
|---|---|---|
| Concept of a key | ❌ **None** | ✅ **`KEYS` clause** |
| Out-of-order events | You handle it | ✅ **`SEQUENCE BY`** |
| Delete markers (`op = 'D'`) | You handle it | ✅ `APPLY AS DELETE WHEN` |
| SCD Type 2 history | Hand-rolled | ✅ `STORED AS SCD TYPE 2` (adds `__START_AT` / `__END_AT`) |
| Requires | SQL warehouse or pipeline | ⚠️ **A Lakeflow pipeline** (serverless or Pro/Advanced) |

⚠️ `AUTO CDC FROM SNAPSHOT` is **incompatible with expectations** (see `../de-associate/03-transformation/08-data-quality.md`).

> Managed connectors expose the same idea declaratively via `table_configuration.scd_type: SCD_TYPE_1 | SCD_TYPE_2` — see [`../lakehouse/resources/pipeline-lakeflow-connect.yml`](../lakehouse/resources/pipeline-lakeflow-connect.yml).

---

## 🔑 Takeaways

- ⭐ **Change detection uses Delta row tracking on the SOURCE, never your logical keys** — `_metadata.row_id` (stable across `MERGE`/`UPDATE`) + `_metadata.row_commit_version`
- Enable **deletion vectors + row tracking + change data feed** on sources for best incremental performance
- ⭐ **Enzyme picks incremental vs. full via a cost model** — incremental is never guaranteed
- Incremental-friendly: **`GROUP BY`, `UNION ALL`, filters, all `JOIN` types, window functions, CTEs**
- Forces full recompute: **recursive CTEs, non-deterministic functions, `SUM`/`AVG` on `FLOAT`/`DOUBLE`, changed UDFs, non-Delta sources**
- ⚠️ **The write-back mechanism is undocumented** — rely on the contract (*MV == full recompute*), not on assumed `MERGE` semantics
- ⭐ **MVs neither create nor remove duplicates** — they mirror the query. `PRIMARY KEY` is informational; MVs support **no identity/surrogate keys**
- One row per key must live **in the query** (`GROUP BY` or `QUALIFY row_number()`)
- ⭐ **SCD1 via MV works but often falls back to full recompute — `AUTO CDC ... STORED AS SCD TYPE 1` is the right tool**, and it needs a **Lakeflow pipeline**
- Rule of thumb: **MV = aggregation/BI serving · streaming table = append-only ingest · `AUTO CDC` = keyed upserts and SCD**

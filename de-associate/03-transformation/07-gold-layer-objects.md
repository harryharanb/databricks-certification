# 3.7 — Gold Layer Objects ⭐⭐

> **Objective:** Understand the **difference between**, and **how to build**, Gold layer objects such as **materialized views, views, streaming tables, and tables** for BI and analytics teams in Unity Catalog.

"Understand the difference between" is comparison-question language. **This is the highest-value file in Domain 3.**

---

## The comparison table ⭐⭐

| | **Table** | **View** | **Materialized view** | **Streaming table** |
|---|---|---|---|---|
| **Stores data?** | ✅ Yes | ❌ **No** — just a saved query | ✅ **Yes** (physically stores results) | ✅ Yes |
| **Computed when?** | On write | ⭐ **On every query** | ⭐ **On refresh** (pre-computed/cached) | On refresh |
| **Refresh style** | Manual / job rewrite | N/A | ⭐ **Incremental** where possible, else full | ⭐ **Incremental append-only** |
| **Reads source** | — | Full source each query | **Changed data** | ⭐ **Only new rows since last update** |
| **Query latency** | Fast | ⚠️ **Slowest** — recomputes each time | ⭐ **Fastest** — results cached | Fast |
| **Data freshness** | As of last write | ⭐ **Always current** | As of last refresh | As of last refresh |
| **Storage cost** | Full | ⭐ **None** | Full | Full |
| **Typical use** | General-purpose | Lightweight logic, security/redaction | ⭐ **BI dashboards, aggregations** | ⭐ **Incremental ingestion, append streams** |

### The one-line distinctions

- **View** = a **saved query**. No storage, always fresh, recomputes every time — **slowest to query**.
- **Materialized view** = **pre-computed and cached results**. "Queries against it can run **much faster** than against regular views." Refreshes **incrementally**.
- **Streaming table** = a table with **incremental/streaming processing** support. Refresh **only evaluates new rows and appends**.
- **Table** = plain stored data you manage yourself.

---

## Views

> A view is "**a saved query against one or more tables**."

```sql
CREATE VIEW catalog.schema.sales_redacted AS
SELECT user_id, email, country, product, total
FROM catalog.schema.sales_raw;
```

**Required permissions to create:**
- `USE CATALOG` on the parent catalog
- `USE SCHEMA` **and** `CREATE TABLE` on the parent schema
- `SELECT` on referenced tables/views

> ⭐ Note the oddity: creating a **view** requires the **`CREATE TABLE`** privilege on the schema.

**To update a view definition or description, you must be the owner** — ⚠️ **the `MANAGE` privilege alone is not sufficient**.

```sql
DROP VIEW IF EXISTS catalog.schema.view_name;   -- owner or MANAGE required
```

**Limitation:** views referencing workspace-local Hive metastore tables are only accessible from that workspace. **Databricks recommends creating views exclusively from Unity Catalog tables/views.**

**Related view types:**

| Type | Purpose |
|---|---|
| **Dynamic views** | Row/column-level access controls and **data masking** (→ Domain 7) |
| **Metric views** | Reusable, centrally maintained business metrics/KPIs |
| **Temporary views** | Session-scoped; ⚠️ **global temp views unsupported on serverless** |

---

## Materialized views ⭐

> Materialized views **cache query results and refresh on a schedule**, unlike standard views that recompute on every query. A standalone materialized view is "a **Unity Catalog managed table** that **physically stores the results of a query**, defined outside of a Lakeflow pipeline."

### How incremental refresh works

Databricks automatically tries to process **only changed data** rather than recomputing the whole query — it "**incrementally processes the changed data** and applies the necessary transformations." In the docs' example, new upstream rows update only the affected aggregation groups — **three rows instead of an entire report**.

| Refresh type | When |
|---|---|
| **Incremental** | Identifies and merges only new/modified data — ⭐ optimal for Delta tables with **row tracking enabled** |
| **Full** | Re-executes the entire query when incremental isn't viable |

### Syntax ⭐

**Ad-hoc:**
```sql
CREATE OR REPLACE MATERIALIZED VIEW mv1 AS
SELECT date, sum(sales) AS sum_of_sales
FROM base_table1
GROUP BY date;
```

**On-trigger** — auto-refreshes when source data changes:
```sql
CREATE OR REPLACE MATERIALIZED VIEW mv_trigger
TRIGGER ON UPDATE
AS SELECT date, sum(sales) AS sum_of_sales FROM base_table1 GROUP BY date;
```

**Scheduled (CRON):**
```sql
CREATE OR REPLACE MATERIALIZED VIEW daily_revenue_by_region
SCHEDULE CRON '0 30 3 * * ?' AT TIME ZONE 'UTC'
AS SELECT date_trunc('day', order_time) AS sales_date, region,
          sum(revenue) AS total_revenue, count(*) AS order_count
FROM orders GROUP BY sales_date, region;
```

**Python (in a pipeline):**
```python
from pyspark import pipelines as dp

@dp.materialized_view
def regional_sales():
    return partners_df.join(sales_df, on="partner_id", how="inner")
```

Refreshes are **synchronous by default**; add **`ASYNC`** to let operations proceed before loading completes.

### ⭐ Infrastructure & cost

> Creation and refresh operations **automatically generate serverless pipelines**. Compute is "**billed as serverless Lakeflow pipelines DBUs**," **independent of your SQL warehouse**. The warehouse **only coordinates**; data processing runs separately. **Costs scale with data volume, not warehouse size.**

This mirrors streaming tables (Domain 2): **a pipeline is created per object, runs serverless, doesn't consume warehouse compute.**

### Use cases

BI dashboards with **minimal query latency** · simplifying ETL orchestration · layered transformations · consistent performance with current insights.

### ⚠️ Limitations

- **Row tracking must be enabled** on Delta sources for incremental refresh
- **Identity columns and surrogate keys unsupported**
- **Change data feed cannot be read from** a materialized view
- ⭐ **Time travel queries not supported**
- **`CLONE` operations not supported**
- Full recomputation may be necessary for some input changes
- Designed for **seconds/minutes** latency, **not milliseconds**
- Not all computations support incremental processing; **UDF behavior changes may not be detected**
- Non-admins need the **`REFRESH` privilege** to view the pipeline
- ⚠️ Underlying files may contain upstream data (**including PII**) not visible in the view definition

---

## Streaming tables

Covered in depth in Domain 2 → `../02-ingestion/06-streaming-tables.md`. The gold-layer essentials:

```sql
CREATE OR REFRESH STREAMING TABLE sales
SCHEDULE EVERY 1 hour
AS SELECT product, price FROM STREAM raw_data;
```

- ⭐ **`STREAM` keyword mandatory**
- **A pipeline is auto-created per streaming table**, runs **serverless**, doesn't use SQL warehouse compute
- ⭐ Refresh "**only evaluates new rows that have arrived after the last update, and appends only the new data**"
- ⚠️ **Definition changes don't reprocess history** → `REFRESH STREAMING TABLE name FULL;`

---

## Choosing between them ⭐⭐

| Requirement | Object |
|---|---|
| **BI dashboard, fast repeated queries, expensive aggregation** | ⭐ **Materialized view** |
| **Always-current results, lightweight logic, no storage cost** | **View** |
| **Column redaction / row filtering for security** | **Dynamic view** (Domain 7) |
| **Incremental ingestion, append-only new rows** | ⭐ **Streaming table** |
| **General-purpose stored dataset you control** | **Table** |
| **Reusable business KPIs across workspaces** | **Metric view** |
| **Sub-second latency** | ❌ **Not a materialized view** — designed for seconds/minutes |
| **Time travel needed** | ❌ **Not a materialized view** — use a table |

### The reasoning shortcut

```
Does it need to store results?
├─ NO  → VIEW (always fresh, slowest, free)
└─ YES → Is the source append-only / streaming?
         ├─ YES → STREAMING TABLE (incremental append)
         └─ NO  → Is it a derived query you want cached?
                  ├─ YES → MATERIALIZED VIEW (incremental refresh)
                  └─ NO  → TABLE
```

---

## Unity Catalog database objects

| Object | Definition |
|---|---|
| **Table** | "A collection of data organized by rows and columns" — the primary securable for tabular data |
| **View** | "A saved query against one or more tables" |
| **Volume** | "A logical volume of **non-tabular** data in cloud object storage" |
| **Function** | "Saved logic that returns a scalar value or set of rows" |
| **Model** | "A machine learning model packaged with MLflow" |

All live in the three-tier hierarchy: **Catalog → Schema → object**. **Managed vs. external** variants apply to tables and volumes (Domain 1/7).

---

## 🔑 Remember

- ⭐⭐ **View = saved query, no storage, recomputes every query, always fresh, slowest**
- ⭐⭐ **Materialized view = physically stores results, refreshes incrementally, fastest to query**
- ⭐⭐ **Streaming table = incremental, evaluates only new rows and appends**
- **Table = plain stored data**
- Creating a view needs **`USE CATALOG` + `USE SCHEMA` + `CREATE TABLE`** — note `CREATE TABLE` for a *view*
- ⭐ **Updating a view definition requires OWNERSHIP — `MANAGE` alone is not enough**
- MV syntax: **`CREATE OR REPLACE MATERIALIZED VIEW`**, with **`TRIGGER ON UPDATE`** or **`SCHEDULE CRON`**
- MVs refresh **synchronously by default**; **`ASYNC`** available
- ⭐ **MVs and streaming tables auto-create serverless pipelines** — billed as **serverless Lakeflow pipelines DBUs**, **independent of the SQL warehouse**; **cost scales with data volume, not warehouse size**
- ⭐ MV incremental refresh needs **row tracking enabled** on Delta sources
- ⚠️ MVs: **no time travel, no CLONE, no identity/surrogate keys, no CDF reads**; **seconds/minutes, not milliseconds**
- Streaming table: **`STREAM` keyword mandatory**; definition changes need a **`FULL` refresh**
- **Volumes hold non-tabular data**

---

## Going deeper

> 📎 **How incremental refresh actually detects changes** (row tracking, the Enzyme
> cost model), whether MVs can produce **duplicates** with logical keys, and using
> MVs as **SCD Type 1** tables →
> [`../../deep-dives/01-mv-incremental-refresh.md`](../../deep-dives/01-mv-incremental-refresh.md)
>
> Not required for the exam — the exam-relevant facts are all above.

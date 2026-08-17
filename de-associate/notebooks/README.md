# Reference notebooks

Two runnable notebooks covering **every PySpark command and SQL statement** the DE Associate exam touches, with a comment on each explaining what it does.

The domain folders explain *concepts*. These are the *syntax* — one place to see it all and try it.

| Notebook | Cells | Covers |
|---|---|---|
| [`pyspark-reference.py`](pyspark-reference.py) | 92 | DataFrame API, Auto Loader, streaming, Delta, UDFs, `dbutils` |
| [`sql-reference.sql`](sql-reference.sql) | 83 | DDL, DML, `MERGE`, `COPY INTO`, governance, row filters, Delta ops |

Both are in **Databricks notebook source format** — import them directly, or clone the repo into a Git folder.

---

## Running them

**PySpark first.** Its section 0 creates the schema, volume and sample files that some SQL cells expect.

1. Import both into your workspace (or use a Git folder)
2. Attach to serverless, or any cluster on DBR 12.2 LTS+
3. Set the `catalog` and `schema` widgets at the top of the PySpark notebook — defaults are `main` / `pyspark_ref`
4. In the SQL notebook, replace `main` / `sql_ref` if you use different names (SQL notebooks can't read Python widgets)
5. **Run all**, top to bottom

You need `CREATE SCHEMA` and `CREATE VOLUME` on a catalog. Both notebooks are **idempotent** — re-run them freely — and end with a commented-out cleanup cell.

---

## ⚠️ What's runnable vs. reference

Most cells execute. A few genuinely can't, and are marked **`REFERENCE ONLY`** with a pointer to a working version:

| Not runnable here | Why | Working version |
|---|---|---|
| **Declarative pipelines** (`@dp.table`) | Only execute inside a Lakeflow pipeline | [`../../lakehouse/src/ingestion/autoloader/d_pipeline_autoloader.py`](../../lakehouse/src/ingestion/autoloader/d_pipeline_autoloader.py) |
| **Expectations** (`EXPECT … ON VIOLATION`) | Pipeline-only clause | [`../../lakehouse/src/ingestion/autoloader/c_streaming_table.sql`](../../lakehouse/src/ingestion/autoloader/c_streaming_table.sql) |
| **`GRANT` / `REVOKE`** | Need principals that exist in *your* account | Commented — substitute a real group and uncomment |
| **`DENY`** | ⚠️ `hive_metastore` only — **not supported by Unity Catalog** | Reference cell with the scope warning |
| **`COPY INTO`** | Needs files at the path | Run the PySpark notebook §0 first, then uncomment |

⚠️ **Neither notebook has been executed against a live workspace.** Both are syntax-checked and written from verified documentation, but expect small fixes on first run — the same caveat as [`../../lakehouse/`](../../lakehouse/).

---

## What's in them

### `pyspark-reference.py`

| § | Topic | § | Topic |
|---|---|---|---|
| 0 | Setup & sample data | 12 | Complex types: arrays, structs, JSON, maps |
| 1 | Reading (incl. `binaryFile`, malformed-record modes) | 13 | String & date functions |
| 2 | Writing (4 modes, `clusterBy`, `mergeSchema`) | 14 | Conditionals |
| 3 | Inspection (`summary` vs `describe`, `explain`) | 15 | UDFs — Python, Pandas, iterator |
| 4 | Columns | 16 | **Auto Loader** — every key option |
| 5 | Filtering | 17 | **Structured Streaming** |
| 6 | Nulls (`.na`) | 18 | Delta ops — `MERGE`, history, time travel |
| 7 | Deduplication | 19 | ⚠️ Declarative pipelines |
| 8 | Aggregations | 20 | Spark config & tuning |
| 9 | Joins & set operations | 21 | `dbutils` — widgets, secrets, task values |
| 10 | Sorting & limiting | 22 | Cleanup |
| 11 | Window functions | | |

### `sql-reference.sql`

| § | Topic | § | Topic |
|---|---|---|---|
| 0 | Setup & sample data | 10 | Views & **dynamic views** |
| 1 | Catalog / schema / volume DDL | 11 | Queries: joins, windows, CTEs, `PIVOT` |
| 2 | Table DDL — managed vs external | 12 | Complex types, `:` operator, `VARIANT` |
| 3 | `ALTER TABLE` | 13 | **`GRANT` / `REVOKE` / `DENY`** |
| 4 | **Constraints** — enforced vs informational | 14 | **Row filters & column masks** |
| 5 | `DESCRIBE` & `SHOW` | 15 | Tags & comments |
| 6 | DML & full `MERGE` | 16 | Delta ops — `OPTIMIZE`, `VACUUM`, `CLONE`, CDF |
| 7 | **`COPY INTO`** | 17 | ⚠️ Expectations |
| 8 | **`read_files` & streaming tables** | 18 | Cleanup |
| 9 | Materialized views | | |

---

## Things the notebooks deliberately surface

Each of these is a comment in the code, not just a fact in a doc:

- **`explode()` drops rows** whose array is `NULL` or empty — `explode_outer()` keeps them
- **`distinct()` can't take a subset; `dropDuplicates(subset)` can** — and which duplicate survives is non-deterministic
- **PySpark `union()` keeps duplicates** (like SQL `UNION ALL`); SQL `UNION` removes them
- **`summary()` has percentiles, `describe()` doesn't**
- **Array subscript `[0]` is 0-based, `element_at()` is 1-based**
- **`cloudFiles.inferColumnTypes` defaults to `false`; `read_files` defaults it to `true`** — same idea, opposite defaults
- **`PRIMARY KEY` and `FOREIGN KEY` are informational only** — not enforced
- **`COPY INTO` is idempotent by default**; `force = 'true'` breaks that
- **Adding an `orderBy` to a `sum()` window** silently turns a partition total into a running total
- **`DENY` isn't supported by Unity Catalog** — and you undo one with `REVOKE`, not `GRANT`
- **Secrets print as `REDACTED`** — but redaction doesn't follow a secret written into a table
- **`CLONE` doesn't copy Unity Catalog tags** — so ABAC protection is lost on a clone

---

## Not covered here

Not notebook-shaped — these stay in the markdown notes:

| Topic | Where |
|---|---|
| Lakeflow Jobs — tasks, triggers, `Run if`, repair | [`../04-lakeflow-jobs/`](../04-lakeflow-jobs/) |
| Bundles, CI/CD, Git folders | [`../05-cicd/`](../05-cicd/) |
| Spark UI, cluster diagnostics | [`../06-troubleshooting/`](../06-troubleshooting/) |
| Compute types, access modes, cost | [`../01-platform/`](../01-platform/) |
| Deployable pipeline and job definitions | [`../../lakehouse/`](../../lakehouse/) |

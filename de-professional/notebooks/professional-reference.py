# Databricks notebook source
# MAGIC %md
# MAGIC # Databricks Data Engineer **Professional** — runnable reference
# MAGIC
# MAGIC Every Professional-only topic, as code you can run, with a comment on each
# MAGIC command saying what it does.
# MAGIC
# MAGIC **This notebook assumes the Associate material.** It does not repeat
# MAGIC `spark.read`/`write`, basic DataFrame ops, `COPY INTO`, grants, row filters or
# MAGIC column masks — those are in
# MAGIC `de-associate/notebooks/pyspark-reference.py` and `sql-reference.sql`.
# MAGIC
# MAGIC | § | Topic | § | Topic |
# MAGIC |---|---|---|---|
# MAGIC | 0 | Setup & sample data | 6 | Deletion vectors, data skipping, **CDF** |
# MAGIC | 1 | UDFs, `transform`, **testing** | 7 | Anonymization, PII, **purging** |
# MAGIC | 2 | Append-only pipelines | 8 | Metadata & discoverability |
# MAGIC | 3 | **Advanced windows**, quarantine | 9 | Repairs, overrides, task values |
# MAGIC | 4 | Sharing & federation | 10 | **Clustering, CLONE, SCD2, ACID** |
# MAGIC | 5 | **System tables**, event logs, alerts | 11 | Cleanup |
# MAGIC
# MAGIC ⚠️ **Not executed against a live workspace.** Syntax-checked and written from
# MAGIC verified docs — expect small fixes on first run.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 0 — Setup & sample data
# MAGIC
# MAGIC Creates everything the rest of the notebook needs. Idempotent — re-run freely.

# COMMAND ----------

# Widgets so you can point this at your own catalog without editing cells.
dbutils.widgets.text("catalog", "main", "Catalog")
dbutils.widgets.text("schema", "de_pro_ref", "Schema")

catalog = dbutils.widgets.get("catalog")
schema = dbutils.widgets.get("schema")

# COMMAND ----------

# Create the schema and a volume for file-based examples.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog}.{schema}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {catalog}.{schema}.files")

# Set the session's current catalog/schema. This is what lets the %sql cells below
# use bare table names — SQL cells cannot read Python widgets, but they DO inherit
# the session's USE CATALOG / USE SCHEMA.
spark.sql(f"USE CATALOG {catalog}")
spark.sql(f"USE SCHEMA {schema}")

VOLUME = f"/Volumes/{catalog}/{schema}/files"
print(f"catalog={catalog}  schema={schema}  volume={VOLUME}")

# COMMAND ----------

# A CDC-shaped source feed: inserts, updates and a delete for the same key.
# "operation" and "updated_at" drive AUTO CDC's APPLY AS DELETE WHEN / SEQUENCE BY.
# Note customer 2's DELETE row carries NULLs — that is the null-payload trap in §1.
from pyspark.sql import Row
from datetime import datetime

cdc_rows = [
    Row(customer_id=1, name="Ada",   email="ada@example.com",  region="EU",
        operation="INSERT", updated_at=datetime(2026, 1, 1, 10, 0)),
    Row(customer_id=2, name="Bo",    email="bo@example.com",   region="US",
        operation="INSERT", updated_at=datetime(2026, 1, 1, 10, 1)),
    Row(customer_id=1, name="Ada L", email="ada@example.com",  region="EU",
        operation="UPDATE", updated_at=datetime(2026, 1, 2, 9, 0)),
    Row(customer_id=3, name="Cy",    email="cy@example.com",   region="APAC",
        operation="INSERT", updated_at=datetime(2026, 1, 2, 9, 5)),
    Row(customer_id=2, name=None,    email=None,               region=None,
        operation="DELETE", updated_at=datetime(2026, 1, 3, 8, 0)),
]
spark.createDataFrame(cdc_rows).write.mode("overwrite").saveAsTable("customer_changes")
display(spark.table("customer_changes"))

# COMMAND ----------

# A sales fact table with the Delta features the Professional exam cares about
# turned on at creation. All three matter later:
#   deletionVectors      -> §6 cheap deletes, §7 why REORG PURGE is needed
#   rowTracking          -> incremental refresh / change detection
#   enableChangeDataFeed -> §6 table_changes()
spark.sql("DROP TABLE IF EXISTS sales")
spark.sql("""
CREATE TABLE sales (
  sale_id      BIGINT,
  sale_date    DATE,
  region       STRING,
  customer_id  BIGINT,
  revenue      DECIMAL(12,2)
)
CLUSTER BY (sale_date, region)
TBLPROPERTIES (
  'delta.enableDeletionVectors' = true,
  'delta.enableRowTracking'     = true,
  'delta.enableChangeDataFeed'  = true
)
""")

spark.sql("""
INSERT INTO sales VALUES
  (1, DATE'2026-01-05', 'EU',   1, 100.00),
  (2, DATE'2026-01-12', 'EU',   1, 150.00),
  (3, DATE'2026-02-03', 'US',   2, 200.00),
  (4, DATE'2026-02-19', 'US',   2, 120.00),
  (5, DATE'2026-03-08', 'APAC', 3, 300.00),
  (6, DATE'2026-03-21', 'EU',   1, 250.00)
""")
display(spark.table("sales"))

# COMMAND ----------

# A users table with PII, for §7 anonymization and purging.
spark.sql("DROP TABLE IF EXISTS users")
spark.sql("""
CREATE TABLE users (
  user_id    BIGINT,
  email      STRING,
  ssn        STRING,
  age        INT,
  postcode   STRING,
  birth_date DATE
) TBLPROPERTIES ('delta.enableDeletionVectors' = true)
""")
spark.sql("""
INSERT INTO users VALUES
  (1, 'ada@example.com', '123-45-6789', 34, 'SW1A 1AA', DATE'1992-04-11'),
  (2, 'bo@example.com',  '987-65-4321', 47, 'EC1A 1BB', DATE'1979-08-02'),
  (3, 'cy@example.com',  '555-11-2222', 29, 'W1A 0AX',  DATE'1997-01-23')
""")
display(spark.table("users"))

# COMMAND ----------

# MAGIC %md
# MAGIC # §1 — Developing code: UDFs, `transform`, testing
# MAGIC
# MAGIC → `../01-python-and-testing/`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1.1 UDFs — three flavours, in ascending order of preference
# MAGIC
# MAGIC ⭐ **Built-in functions > Pandas UDF > Python UDF.** A Python UDF is a black box
# MAGIC to the optimizer and serializes row-by-row; a Pandas UDF works on vectorized
# MAGIC batches via Arrow.

# COMMAND ----------

# Python UDF — one row at a time. Simplest, slowest.
# @udf's returnType must match what the function actually returns, or you get NULLs.
from pyspark.sql.functions import udf, col
from pyspark.sql.types import StringType

@udf(returnType=StringType())
def mask_email_py(email):
    if email is None:                    # UDFs must handle NULL themselves
        return None
    user, _, domain = email.partition("@")
    return f"{user[0]}***@{domain}"

display(spark.table("users").withColumn("masked", mask_email_py(col("email"))))

# COMMAND ----------

# Pandas UDF — operates on a pandas Series per batch (Arrow-serialized). Much faster.
# The type hint (pd.Series -> pd.Series) is REQUIRED; it tells Spark the UDF kind.
import pandas as pd
from pyspark.sql.functions import pandas_udf

@pandas_udf("string")
def mask_email_pandas(emails: pd.Series) -> pd.Series:
    return emails.str.replace(r"(?<=.).*?(?=@)", "***", regex=True)

display(spark.table("users").withColumn("masked", mask_email_pandas(col("email"))))

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ A **Unity Catalog Python UDF** is governed like a table — it is created once,
# MAGIC granted with `GRANT EXECUTE`, and callable from SQL by any workspace.
# MAGIC That governance is the reason to prefer it over a notebook-local UDF.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- A UC-registered Python UDF. Note the $$ ... $$ body delimiters.
# MAGIC CREATE OR REPLACE FUNCTION mask_email(email STRING)
# MAGIC RETURNS STRING
# MAGIC LANGUAGE PYTHON
# MAGIC AS $$
# MAGIC   if email is None: return None
# MAGIC   user, _, domain = email.partition("@")
# MAGIC   return f"{user[0]}***@{domain}"
# MAGIC $$;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Call it from SQL like any built-in.
# MAGIC SELECT user_id, email, mask_email(email) AS masked FROM users;

# COMMAND ----------

# MAGIC %md
# MAGIC ```sql
# MAGIC -- REFERENCE ONLY — needs a group that exists in your account.
# MAGIC GRANT EXECUTE ON FUNCTION mask_email TO `analysts`;
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1.2 `DataFrame.transform` — the pattern that makes pipelines testable ⭐⭐
# MAGIC
# MAGIC Each step is a plain function `DataFrame -> DataFrame`. That is what lets you
# MAGIC unit-test a transformation without a pipeline, a job, or any I/O.

# COMMAND ----------

# Each function is independently testable — no Spark session state, no tables.
from pyspark.sql.functions import upper, trim

def clean_nulls(df):
    # Fill missing revenue with 0, then drop rows with no key at all.
    return df.na.fill({"revenue": 0}).na.drop(subset=["sale_id"])

def standardize_types(df):
    # Cast to the target schema explicitly rather than trusting inference.
    return (df
        .withColumn("sale_id", col("sale_id").cast("bigint"))
        .withColumn("revenue", col("revenue").cast("decimal(12,2)")))

def normalize_region(df):
    # Trim and upper-case so 'us ' and 'US' collapse to one value.
    return df.withColumn("region", upper(trim(col("region"))))

# .transform() chains them left-to-right and reads top-down.
silver = (spark.table("sales")
    .transform(clean_nulls)
    .transform(standardize_types)
    .transform(normalize_region))
display(silver)

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1.3 Testing with `pyspark.testing` ⭐⭐

# COMMAND ----------

# assertDataFrameEqual compares data AND schema. It raises on mismatch and returns
# None on success — so "no output" means the test passed.
from pyspark.testing import assertDataFrameEqual

actual = spark.createDataFrame([("  us  ",)], ["region"]).transform(normalize_region)
expected = spark.createDataFrame([("US",)], ["region"])
assertDataFrameEqual(actual, expected)
print("PASS — normalize_region trims and upper-cases")

# COMMAND ----------

# For floats, use rtol/atol instead of exact equality. The tolerance formula is:
#     absolute(a - b) <= (atol + rtol * absolute(b))
a = spark.createDataFrame([(0.1 + 0.2,)], ["v"])
b = spark.createDataFrame([(0.3,)], ["v"])
assertDataFrameEqual(a, b, rtol=1e-6)     # exact equality would FAIL here
print("PASS — float comparison within tolerance")

# COMMAND ----------

# assertSchemaEqual checks ONLY the schema — useful when data volume is irrelevant
# but column names/types/nullability must not drift.
from pyspark.testing import assertSchemaEqual

assertSchemaEqual(actual.schema, expected.schema)
print("PASS — schemas match")

# COMMAND ----------

# Order-insensitive comparison: by default row order matters.
# checkRowOrder=False (the default) sorts before comparing.
x = spark.createDataFrame([(1,), (2,)], ["n"])
y = spark.createDataFrame([(2,), (1,)], ["n"])
assertDataFrameEqual(x, y)                       # passes — order ignored
print("PASS — row order ignored by default")

# COMMAND ----------

# MAGIC %md
# MAGIC ```python
# MAGIC # REFERENCE ONLY — pytest runs as a file in CI, not as a notebook cell.
# MAGIC # The point: unit tests need NO workspace, so they run before deploy.
# MAGIC import pytest
# MAGIC from pyspark.sql import SparkSession
# MAGIC
# MAGIC @pytest.fixture(scope="session")
# MAGIC def spark():
# MAGIC     return SparkSession.builder.getOrCreate()   # on Databricks it already exists
# MAGIC
# MAGIC def test_clean_nulls_drops_missing_id(spark):
# MAGIC     actual = spark.createDataFrame(
# MAGIC         [(1, 100.0), (None, 50.0)], ["sale_id", "revenue"]
# MAGIC     ).transform(clean_nulls)
# MAGIC     expected = spark.createDataFrame([(1, 100.0)], ["sale_id", "revenue"])
# MAGIC     assertDataFrameEqual(actual, expected)
# MAGIC ```
# MAGIC
# MAGIC ⭐ **The CI ordering that gets tested:**
# MAGIC `pytest tests/unit` (no workspace) → `bundle deploy --target dev` →
# MAGIC `bundle run integration_tests`.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 1.4 AUTO CDC — ⚠️ REFERENCE ONLY
# MAGIC
# MAGIC `AUTO CDC` (formerly `APPLY CHANGES`) runs **only inside a Lakeflow declarative
# MAGIC pipeline** — not in a notebook, not in a SQL warehouse, and *"not supported by
# MAGIC Apache Spark Declarative Pipelines."*
# MAGIC
# MAGIC ```sql
# MAGIC -- 1. the target streaming table — NO query body
# MAGIC CREATE OR REFRESH STREAMING TABLE dim_customer;
# MAGIC
# MAGIC -- 2. a separate flow supplies the merge semantics
# MAGIC -- clause order is fixed by the grammar, not stylistic:
# MAGIC -- KEYS -> APPLY AS DELETE/TRUNCATE WHEN -> SEQUENCE BY -> COLUMNS -> STORED AS
# MAGIC CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
# MAGIC FROM stream(customer_changes)
# MAGIC KEYS (customer_id)              -- the business key
# MAGIC APPLY AS DELETE WHEN operation = 'DELETE'
# MAGIC SEQUENCE BY updated_at          -- resolves out-of-order events
# MAGIC COLUMNS * EXCEPT (operation)
# MAGIC STORED AS SCD TYPE 2;           -- adds __START_AT / __END_AT
# MAGIC ```
# MAGIC
# MAGIC | Order | Clause | Purpose |
# MAGIC |---|---|---|
# MAGIC | 1 | `KEYS` | which columns identify a unique record |
# MAGIC | 2 | `APPLY AS DELETE WHEN` | ⭐ **omit it and deletes become upserts = soft delete** — ⚠️ must precede `SEQUENCE BY` |
# MAGIC | 3 | `SEQUENCE BY` | orders changes chronologically — ⚠️ must be sortable, no NULLs |
# MAGIC | 4 | `STORED AS SCD TYPE 1\|2` | overwrite vs. version |
# MAGIC
# MAGIC ⚠️⭐⭐ **You cannot stream directly from an AUTO CDC target** — downstream must
# MAGIC read its **change feed** (§6).
# MAGIC
# MAGIC ⚠️ **`AUTO CDC FROM SNAPSHOT` is Python-only** and is **incompatible with expectations**.
# MAGIC
# MAGIC → full detail: `../01-python-and-testing/04-auto-cdc.md` ·
# MAGIC `../../deep-dives/03-read-write-apis-and-merge-targets.md`

# COMMAND ----------

# The null-payload trap from the deep dive, made concrete.
# Customer 2's DELETE row has name=NULL, email=NULL. Under SCD Type 1 an upsert
# writes ALL projected columns — so a soft delete would blank the row.
display(spark.sql("SELECT * FROM customer_changes WHERE operation = 'DELETE'"))

# COMMAND ----------

# The fix belongs in the source view: fall back to the previous value.
# Here we simulate a before-image with last_value(...) IGNORE NULLS over the key.
spark.sql("""
CREATE OR REPLACE TEMPORARY VIEW customer_changes_enriched AS
SELECT
  customer_id,
  -- carry the last non-null value forward so a null delete payload cannot blank the row
  last_value(name  IGNORE NULLS) OVER (PARTITION BY customer_id ORDER BY updated_at) AS name,
  last_value(email IGNORE NULLS) OVER (PARTITION BY customer_id ORDER BY updated_at) AS email,
  updated_at,
  operation,
  CASE WHEN operation = 'DELETE' THEN 'Y' ELSE 'N' END AS dlt_ind   -- soft-delete flag
FROM customer_changes
""")
display(spark.sql("SELECT * FROM customer_changes_enriched ORDER BY customer_id, updated_at"))

# COMMAND ----------

# MAGIC %md
# MAGIC # §2 — Append-only pipelines
# MAGIC
# MAGIC → `../02-ingestion/01-append-only-pipelines.md`

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐⭐ **A Spark structured stream reading a Delta table requires an append-only
# MAGIC source.** Update or delete rows upstream and downstream streams fail.
# MAGIC
# MAGIC | Option | Behaviour |
# MAGIC |---|---|
# MAGIC | `ignoreDeletes` | skips commits that delete whole partitions |
# MAGIC | `ignoreChanges` (legacy) | ⚠️ **re-emits rewritten files** — duplicates downstream |
# MAGIC | ⭐ `skipChangeCommits` | **skips change commits entirely** — supersedes `ignoreChanges` |
# MAGIC
# MAGIC ⚠️ `skipChangeCommits` means downstream **keeps the deleted row** — a GDPR problem,
# MAGIC not a fix (§7).

# COMMAND ----------

# Reading a Delta table as a stream. Without skipChangeCommits, the DELETE we run
# in §6 would fail this stream on its next run.
stream_df = (spark.readStream
    .format("delta")
    .option("skipChangeCommits", "true")   # survive updates/deletes upstream
    .table("sales"))

print(f"isStreaming = {stream_df.isStreaming}")   # True — nothing has executed yet

# COMMAND ----------

# MAGIC %md
# MAGIC # §3 — Advanced windows & quarantining
# MAGIC
# MAGIC → `../03-transformation/`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3.1 Window frames — ⭐ the `orderBy` gotcha
# MAGIC
# MAGIC **Adding an `orderBy` to an aggregate window silently changes its meaning**
# MAGIC from a partition total to a running total. This is the single most-tested
# MAGIC window subtlety.

# COMMAND ----------

# Same sum(), two windows, two completely different answers.
from pyspark.sql.window import Window
from pyspark.sql.functions import sum as _sum, row_number, lag, lead, rank, dense_rank

w_total   = Window.partitionBy("region")                        # NO orderBy -> partition total
w_running = Window.partitionBy("region").orderBy("sale_date")   # orderBy    -> RUNNING total

display(spark.table("sales")
    .withColumn("region_total",   _sum("revenue").over(w_total))
    .withColumn("running_total",  _sum("revenue").over(w_running))
    .orderBy("region", "sale_date"))

# COMMAND ----------

# Explicit frames. rowsBetween counts ROWS; rangeBetween counts VALUES of the
# orderBy column — they differ whenever the ordering column has ties.
w_explicit = (Window.partitionBy("region").orderBy("sale_date")
              .rowsBetween(Window.unboundedPreceding, Window.currentRow))

# A 2-row trailing window (previous row + current row).
w_trailing = Window.partitionBy("region").orderBy("sale_date").rowsBetween(-1, 0)

display(spark.table("sales")
    .withColumn("running", _sum("revenue").over(w_explicit))
    .withColumn("trailing_2", _sum("revenue").over(w_trailing))
    .orderBy("region", "sale_date"))

# COMMAND ----------

# lag/lead for period-over-period change — the classic analytics ask.
w = Window.partitionBy("region").orderBy("sale_date")
display(spark.table("sales")
    .withColumn("prev", lag("revenue", 1).over(w))
    .withColumn("next", lead("revenue", 1).over(w))
    # nullif guards against divide-by-zero; the first row per region has prev = NULL
    .withColumn("change_pct",
                (col("revenue") - col("prev")) / col("prev") * 100)
    .orderBy("region", "sale_date"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- QUALIFY filters on a window result without a subquery. ⭐ Databricks-specific
# MAGIC -- and much cleaner than the nested SELECT ... WHERE rn = 1 idiom.
# MAGIC SELECT
# MAGIC   region, sale_date, revenue,
# MAGIC   row_number()  OVER (PARTITION BY region ORDER BY revenue DESC) AS rn,
# MAGIC   rank()        OVER (PARTITION BY region ORDER BY revenue DESC) AS rnk,
# MAGIC   dense_rank()  OVER (PARTITION BY region ORDER BY revenue DESC) AS dense
# MAGIC FROM sales
# MAGIC QUALIFY rn <= 2;          -- top 2 per region

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Deduplicate to the latest row per key — the single most useful window idiom.
# MAGIC -- This is what AUTO CDC's SEQUENCE BY does for you automatically.
# MAGIC SELECT * EXCEPT (rn) FROM (
# MAGIC   SELECT *, row_number() OVER (PARTITION BY customer_id ORDER BY updated_at DESC) AS rn
# MAGIC   FROM customer_changes
# MAGIC ) WHERE rn = 1;

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ **`row_number` vs `rank` vs `dense_rank` on ties (10, 10, 9):**
# MAGIC `row_number` → 1,2,3 · `rank` → 1,1,3 (gap) · `dense_rank` → 1,1,2 (no gap).

# COMMAND ----------

# MAGIC %md
# MAGIC ## 3.2 Quarantine — keep bad rows instead of dropping them ⭐
# MAGIC
# MAGIC `expect_all_or_drop` discards invalid rows. Quarantining writes the **same rows**
# MAGIC to a second table so they can be inspected and replayed.

# COMMAND ----------

# Define the rules ONCE and derive both filters from them — that is the whole trick.
# If the two filters are written independently they drift and rows go missing.
from pyspark.sql.functions import expr, current_timestamp, lit

RULES = {
    "valid_id":     "sale_id IS NOT NULL",
    "valid_amount": "revenue >= 0",
    "known_region": "region IN ('US','EU','APAC')",
}
VALID = " AND ".join(RULES.values())
INVALID = f"NOT({VALID})"
print("VALID  :", VALID)
print("INVALID:", INVALID)

# COMMAND ----------

# Add a deliberately bad row so the split has something to catch.
spark.sql("INSERT INTO sales VALUES (7, DATE'2026-03-25', 'MARS', 9, -50.00)")

clean = spark.table("sales").filter(expr(VALID))
# Tag each quarantined row with WHY it failed — without this the table is useless.
quarantined = (spark.table("sales").filter(expr(INVALID))
    .withColumn("_quarantined_at", current_timestamp())
    .withColumn("_failed_rules", expr(
        " || ".join(f"CASE WHEN NOT({c}) THEN '{n};' ELSE '' END"
                    for n, c in RULES.items()))))

print(f"clean={clean.count()}  quarantined={quarantined.count()}")
display(quarantined)

# COMMAND ----------

# MAGIC %md
# MAGIC ⚠️ **`NOT(...)` and NULLs.** SQL three-valued logic means `NOT(NULL >= 0)` is
# MAGIC `NULL`, not `TRUE` — so a row can fail `VALID` *and* fail `INVALID`, vanishing
# MAGIC from both outputs. Guard rules with `IS NOT NULL` (as `valid_id` does) or wrap
# MAGIC with `coalesce(..., false)`.

# COMMAND ----------

# Proof: the two filters must sum to the total, or rows are being silently lost.
total = spark.table("sales").count()
print(f"{clean.count()} + {quarantined.count()} = {clean.count() + quarantined.count()}  (total {total})")
assert clean.count() + quarantined.count() == total, "rows lost to NULL logic!"
print("PASS — no rows lost")

# COMMAND ----------

# MAGIC %md
# MAGIC # §4 — Delta Sharing & Lakehouse Federation
# MAGIC
# MAGIC → `../04-sharing-federation/`
# MAGIC
# MAGIC ⚠️ **Mostly REFERENCE ONLY** — these need a second metastore, a recipient, or a
# MAGIC live external database. The *decisions* are what the exam tests.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4.1 Delta Sharing — D2D vs D2O ⭐
# MAGIC
# MAGIC | | **D2D** (Databricks-to-Databricks) | **D2O** (Databricks-to-Open) |
# MAGIC |---|---|---|
# MAGIC | Recipient | has Unity Catalog | ⭐ **any** Delta Sharing client |
# MAGIC | Auth | ⭐ **metastore sharing identifier** | ⭐ **bearer token + credential file** |
# MAGIC | Views | ✅ shareable | ❌ **not supported** |
# MAGIC | Notebooks | ✅ shareable | ❌ |
# MAGIC | Token expiry | n/a | ⚠️ must be rotated |
# MAGIC
# MAGIC ⭐ **The decision rule: recipient on Unity Catalog → D2D. Anyone else → D2O.**
# MAGIC
# MAGIC ```sql
# MAGIC -- REFERENCE ONLY — requires provider privileges on the metastore.
# MAGIC CREATE SHARE sales_share;
# MAGIC ALTER SHARE sales_share ADD TABLE main.gold.fact_sales;
# MAGIC
# MAGIC -- D2D: identified by the recipient's metastore sharing identifier
# MAGIC CREATE RECIPIENT partner_uc
# MAGIC   USING ID 'aws:us-west-2:19a84bee-54bc-43a2-87de-023d0ec16016';
# MAGIC
# MAGIC -- D2O: no ID -> Databricks issues a token + credential file
# MAGIC CREATE RECIPIENT partner_open;
# MAGIC
# MAGIC GRANT SELECT ON SHARE sales_share TO RECIPIENT partner_uc;
# MAGIC
# MAGIC -- Recipient side: mount the share as a catalog
# MAGIC CREATE CATALOG shared_sales USING SHARE provider_name.sales_share;
# MAGIC ```

# COMMAND ----------

# MAGIC %sql
# MAGIC -- These DO run — they just return empty unless shares exist. Useful for
# MAGIC -- confirming whether anything is shared with or by you.
# MAGIC SHOW SHARES;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Providers who have shared data WITH you.
# MAGIC SHOW PROVIDERS;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 4.2 Lakehouse Federation ⭐
# MAGIC
# MAGIC ⭐ **Query federation reads external data *in place*** — no copy, no ingestion.
# MAGIC
# MAGIC | | **Query federation** | **Ingestion** |
# MAGIC |---|---|---|
# MAGIC | Data movement | ⭐ **none — queried in place** | copied into Delta |
# MAGIC | Freshness | ⭐ always current | as of last load |
# MAGIC | Performance | ⚠️ bounded by the source system | Delta-native |
# MAGIC | Use for | exploration, one-off joins, migration | production pipelines |
# MAGIC
# MAGIC ⚠️ **Don't build production pipelines on federation** — every query hits the
# MAGIC operational database.
# MAGIC
# MAGIC ```sql
# MAGIC -- REFERENCE ONLY — needs a reachable database and credentials.
# MAGIC -- A CONNECTION is a metastore-level object holding the credentials.
# MAGIC CREATE CONNECTION pg_conn TYPE POSTGRESQL
# MAGIC OPTIONS (host 'db.example.com', port '5432',
# MAGIC          user 'svc', password secret('db_creds','pg_pw'));
# MAGIC
# MAGIC -- A FOREIGN CATALOG mirrors the remote database into the 3-level namespace.
# MAGIC CREATE FOREIGN CATALOG pg_catalog USING CONNECTION pg_conn
# MAGIC OPTIONS (database 'production');
# MAGIC
# MAGIC -- Then query it like any UC table — the scan is pushed to Postgres.
# MAGIC SELECT * FROM pg_catalog.public.customers LIMIT 10;
# MAGIC ```

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Runs anywhere: lists connections you can see. Empty is a valid answer.
# MAGIC SHOW CONNECTIONS;

# COMMAND ----------

# MAGIC %md
# MAGIC # §5 — Monitoring & alerting
# MAGIC
# MAGIC → `../05-monitoring-alerting/`
# MAGIC
# MAGIC ⭐⭐ **System tables are the highest-value runnable topic in this section.**

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5.1 System tables ⭐⭐
# MAGIC
# MAGIC | Table | Answers |
# MAGIC |---|---|
# MAGIC | `system.billing.usage` | ⭐ what is this costing, by job/SKU |
# MAGIC | `system.lakeflow.job_run_timeline` | ⭐ run history, failures, duration |
# MAGIC | `system.access.audit` | ⭐ who did what, when |
# MAGIC | `system.query.history` | which queries ran, how long |
# MAGIC
# MAGIC ⚠️ **System schemas must be enabled per metastore**, and access is granted
# MAGIC separately — being a workspace admin is not enough.

# COMMAND ----------

# MAGIC %md
# MAGIC ```sql
# MAGIC -- REFERENCE ONLY — metastore-admin only.
# MAGIC GRANT USE CATALOG ON CATALOG system          TO `data-ops`;
# MAGIC GRANT USE SCHEMA  ON SCHEMA  system.lakeflow TO `data-ops`;
# MAGIC GRANT SELECT      ON SCHEMA  system.lakeflow TO `data-ops`;
# MAGIC ```

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Which schemas are actually enabled on this metastore. Run this FIRST —
# MAGIC -- if a schema is missing, the queries below fail with TABLE_OR_VIEW_NOT_FOUND.
# MAGIC SHOW SCHEMAS IN system;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Cost attribution: DBUs by job over 30 days. usage_metadata is a struct —
# MAGIC -- job_id is NULL for non-job usage (SQL warehouses, interactive clusters).
# MAGIC SELECT usage_metadata.job_id,
# MAGIC        sku_name,
# MAGIC        sum(usage_quantity) AS dbus
# MAGIC FROM system.billing.usage
# MAGIC WHERE usage_date >= current_date() - INTERVAL 30 DAYS
# MAGIC GROUP BY 1, 2
# MAGIC ORDER BY dbus DESC
# MAGIC LIMIT 20;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Reliability: run counts, failures and average duration per job.
# MAGIC -- ⭐ job_run_timeline has one row per run PERIOD, so filter on period_start_time.
# MAGIC SELECT job_id,
# MAGIC        count(*)                                          AS runs,
# MAGIC        sum(CASE WHEN result_state = 'FAILED' THEN 1 END)  AS failures,
# MAGIC        avg(unix_timestamp(period_end_time)
# MAGIC            - unix_timestamp(period_start_time))           AS avg_secs
# MAGIC FROM system.lakeflow.job_run_timeline
# MAGIC WHERE period_start_time >= current_date() - INTERVAL 7 DAYS
# MAGIC GROUP BY job_id
# MAGIC ORDER BY failures DESC NULLS LAST
# MAGIC LIMIT 20;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Audit: destructive or permission-changing actions in the last 7 days.
# MAGIC -- ⭐ This is the table you cite as PROOF of GDPR erasure (§7).
# MAGIC SELECT event_time, user_identity.email, action_name, request_params
# MAGIC FROM system.access.audit
# MAGIC WHERE service_name = 'unityCatalog'
# MAGIC   AND action_name IN ('deleteTable', 'updatePermissions')
# MAGIC   AND event_date >= current_date() - INTERVAL 7 DAYS
# MAGIC ORDER BY event_time DESC
# MAGIC LIMIT 50;

# COMMAND ----------

# MAGIC %md
# MAGIC ⚠️ Streaming from a system table needs **DBR 16.4+** and ⭐ **`skipChangeCommits = true`**
# MAGIC — system tables are not append-only, so they hit the same constraint as any
# MAGIC mutable Delta source (§2). Queries lagging beyond the **7-day time-travel
# MAGIC retention** will fail.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5.2 Pipeline event logs ⭐⭐
# MAGIC
# MAGIC ```sql
# MAGIC -- REFERENCE ONLY — needs a real pipeline_id.
# MAGIC SELECT * FROM event_log('<pipeline_id>');            -- default hidden location
# MAGIC SELECT * FROM <catalog>.<schema>.<event_log_table>;  -- published location
# MAGIC
# MAGIC -- ⭐ Data-quality metrics live in a nested JSON `details` column,
# MAGIC -- addressed with the `:` operator.
# MAGIC SELECT
# MAGIC   timestamp,
# MAGIC   details:flow_progress.status_name                  AS status,
# MAGIC   details:flow_progress.data_quality.dropped_records AS dropped,
# MAGIC   details:flow_progress.data_quality.passed_records  AS passed
# MAGIC FROM event_log('<pipeline_id>')
# MAGIC WHERE event_type = 'flow_progress'
# MAGIC ORDER BY timestamp DESC;
# MAGIC ```
# MAGIC
# MAGIC ⭐ **`event_type` values worth knowing:** `flow_progress` (quality + rows),
# MAGIC `update_progress` (pipeline state), `flow_definition` (lineage).

# COMMAND ----------

# The `:` JSON path operator works on any JSON string column — practise it here so
# the event-log query above is familiar even without a pipeline.
spark.sql("""
CREATE OR REPLACE TEMPORARY VIEW fake_events AS
SELECT 'flow_progress' AS event_type,
       '{"flow_progress":{"status_name":"COMPLETED","data_quality":{"dropped_records":3,"passed_records":97}}}' AS details
""")
display(spark.sql("""
SELECT details:flow_progress.status_name                  AS status,
       details:flow_progress.data_quality.dropped_records AS dropped,
       details:flow_progress.data_quality.passed_records  AS passed
FROM fake_events
"""))

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5.3 REST API & CLI monitoring
# MAGIC
# MAGIC ```bash
# MAGIC # REFERENCE ONLY — CLI, not notebook cells.
# MAGIC databricks jobs list --output json
# MAGIC databricks jobs list-runs --job-id <id> --limit 25
# MAGIC databricks jobs get-run-output <run-id>
# MAGIC databricks jobs repair-run <run-id> --rerun-all-failed-tasks   # ⭐ §9
# MAGIC
# MAGIC databricks pipelines list-pipeline-events <pipeline-id>
# MAGIC databricks pipelines start-update <pipeline-id>
# MAGIC ```

# COMMAND ----------

# The SDK DOES run in a notebook — it picks up unified auth automatically,
# so there is no token to configure when running inside the workspace.
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
me = w.current_user.me()
print(f"authenticated as: {me.user_name}")

# COMMAND ----------

# List recent job runs and flag failures. Safe/read-only.
# ⚠️ On a workspace with many jobs this is slow — it is one API call per job.
runs = []
for job in list(w.jobs.list())[:5]:                 # cap at 5 jobs for the demo
    for run in list(w.jobs.list_runs(job_id=job.job_id, limit=5)):
        state = run.state.result_state if run.state else None
        runs.append((job.settings.name, run.run_id, str(state)))

for name, run_id, state in runs[:20]:
    flag = "FAILED " if state == "FAILED" else "       "
    print(f"{flag}{name}  run {run_id}  {state}")
print(f"\n{len(runs)} runs inspected")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 5.4 SQL Alerts — the four canonical data-quality queries ⭐
# MAGIC
# MAGIC An alert is a **query + a condition + a schedule**. The query must return a
# MAGIC single value the condition can compare.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 1. FRESHNESS — how stale is the table? Alert when hours_stale > N.
# MAGIC -- ⭐ The most broadly useful alert: it catches a silently-dead pipeline,
# MAGIC -- which no failure alert would ever fire for.
# MAGIC SELECT timestampdiff(HOUR, max(sale_date), current_date()) AS hours_stale
# MAGIC FROM sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 2. VOLUME ANOMALY — today vs. the trailing 7-day average. Alert when ratio < 0.5.
# MAGIC -- nullif guards the divide when the baseline is empty.
# MAGIC WITH today AS (
# MAGIC   SELECT count(*) AS n FROM sales WHERE sale_date = current_date()
# MAGIC ),
# MAGIC baseline AS (
# MAGIC   SELECT avg(n) AS avg_n FROM (
# MAGIC     SELECT count(*) AS n FROM sales
# MAGIC     WHERE sale_date BETWEEN current_date() - 8 AND current_date() - 1
# MAGIC     GROUP BY sale_date)
# MAGIC )
# MAGIC SELECT today.n / nullif(baseline.avg_n, 0) AS ratio FROM today, baseline;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 3. REFERENTIAL INTEGRITY — orphaned facts. Alert when orphans > 0.
# MAGIC -- ⭐ LEFT ANTI JOIN is the right tool: it keeps left rows with NO match,
# MAGIC -- and unlike NOT IN it is not broken by NULLs.
# MAGIC SELECT count(*) AS orphans
# MAGIC FROM sales s
# MAGIC LEFT ANTI JOIN users u ON s.customer_id = u.user_id;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- 4. QUARANTINE RATE — how much data is failing validation right now.
# MAGIC SELECT count(*) AS bad_rows
# MAGIC FROM sales
# MAGIC WHERE NOT (sale_id IS NOT NULL AND revenue >= 0 AND region IN ('US','EU','APAC'));

# COMMAND ----------

# MAGIC %md
# MAGIC # §6 — Cost & performance
# MAGIC
# MAGIC → `../06-cost-performance/`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6.1 Deletion vectors ⭐
# MAGIC
# MAGIC ```
# MAGIC WITHOUT deletion vectors        WITH deletion vectors
# MAGIC DELETE 1 row                    DELETE 1 row
# MAGIC      │                               │
# MAGIC      ▼                               ▼
# MAGIC rewrite the WHOLE file          write a small DV marking
# MAGIC (expensive)                     row N as deleted (cheap)
# MAGIC                                      │
# MAGIC                                      ▼
# MAGIC                                 reads apply the DV at query time
# MAGIC ```
# MAGIC
# MAGIC ⚠️⭐ **The compliance consequence:** a deleted row is *hidden*, not *gone* —
# MAGIC it is still in the Parquet file until `REORG ... APPLY (PURGE)` rewrites it.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Enabling deletion vectors. Our `sales` table already has them on.
# MAGIC -- ALTER TABLE sales SET TBLPROPERTIES ('delta.enableDeletionVectors' = true);
# MAGIC -- Iceberg uses its own property: 'iceberg.enableDeletionVectors'
# MAGIC DESCRIBE DETAIL sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Every table property in one place — confirms DVs, row tracking and CDF.
# MAGIC SHOW TBLPROPERTIES sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Delete the bad row from §3. With DVs on, this writes a small vector file
# MAGIC -- instead of rewriting the whole data file.
# MAGIC DELETE FROM sales WHERE region = 'MARS';

# COMMAND ----------

# MAGIC %sql
# MAGIC -- ⭐ The operation metrics show what actually happened. With DVs enabled look
# MAGIC -- for numDeletionVectorsAdded; without them you would see files rewritten.
# MAGIC SELECT version, operation, operationMetrics
# MAGIC FROM (DESCRIBE HISTORY sales)
# MAGIC ORDER BY version DESC
# MAGIC LIMIT 3;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6.2 Data skipping ⭐
# MAGIC
# MAGIC Delta keeps **min/max stats per file**. A query whose predicate falls outside a
# MAGIC file's range skips that file entirely.
# MAGIC
# MAGIC ⚠️ ⭐ **Stats are collected on the first 32 columns by default.** A predicate on
# MAGIC column 40 gets no skipping at all — which is why column ORDER matters, or you
# MAGIC name the columns explicitly.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Name the columns that actually appear in WHERE clauses.
# MAGIC -- ⚠️ Long strings make poor stats columns — min/max on free text rarely prunes.
# MAGIC ALTER TABLE sales SET TBLPROPERTIES (
# MAGIC   'delta.dataSkippingStatsColumns' = 'sale_date,region,customer_id'
# MAGIC );

# COMMAND ----------

# MAGIC %sql
# MAGIC -- numFiles and sizeInBytes tell you whether you have a small-file problem —
# MAGIC -- the usual root cause of poor skipping.
# MAGIC DESCRIBE DETAIL sales;

# COMMAND ----------

# EXPLAIN shows the physical plan. On a real table you would confirm here that
# the scan is pruned; on a 6-row table there is nothing to skip, so this is about
# learning to READ the plan rather than the numbers.
spark.sql("SELECT * FROM sales WHERE sale_date = DATE'2026-03-08'").explain(True)

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ **Query-profile triage order** (`../06-cost-performance/04-query-profile.md`):
# MAGIC
# MAGIC 1. Reading far more data than needed → **data skipping**. Fix layout first.
# MAGIC 2. One operator dominating → `SortMergeJoin` on a small table → **broadcast it**;
# MAGIC    `CartesianProduct` → ⚠️ **missing join condition**.
# MAGIC 3. Work unevenly distributed → **skew** (max task time ≫ median). Check AQE.
# MAGIC 4. **Only now** consider more compute.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 6.3 Change Data Feed ⭐⭐
# MAGIC
# MAGIC ⭐ **CDF is how you read changes from a table you cannot stream from** —
# MAGIC most importantly an `AUTO CDC` target.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Enabling CDF. Our `sales` table already has it on from creation.
# MAGIC -- ALTER TABLE sales SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
# MAGIC --
# MAGIC -- ⚠️ CDF only records changes made AFTER it was enabled. Turning it on does
# MAGIC -- not backfill history.
# MAGIC SELECT version, operation FROM (DESCRIBE HISTORY sales) ORDER BY version;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Make a change so the feed has something in it.
# MAGIC UPDATE sales SET revenue = 175.00 WHERE sale_id = 2;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- table_changes(table, startVersion, endVersion) — batch read of the feed.
# MAGIC -- ⭐ The metadata columns are _change_type, _commit_version, _commit_timestamp.
# MAGIC SELECT * FROM table_changes('sales', 0)
# MAGIC ORDER BY _commit_version, sale_id;

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐⭐ **The four `_change_type` values:**
# MAGIC
# MAGIC | Value | Meaning |
# MAGIC |---|---|
# MAGIC | `insert` | new row |
# MAGIC | `delete` | removed row |
# MAGIC | `update_preimage` | ⭐ the row **before** the update |
# MAGIC | `update_postimage` | ⭐ the row **after** the update |
# MAGIC
# MAGIC ⚠️ **An UPDATE produces TWO rows.** Forgetting that double-counts every metric
# MAGIC computed off the feed — the classic CDF bug.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Current state of changed rows only — filter out preimages to avoid the
# MAGIC -- double-count above.
# MAGIC SELECT * FROM table_changes('sales', 0)
# MAGIC WHERE _change_type IN ('insert', 'update_postimage');

# COMMAND ----------

# MAGIC %sql
# MAGIC -- By timestamp instead of version. Format: 'yyyy-MM-dd HH:mm:ss.SSS'
# MAGIC -- ⚠️ A timestamp before the table existed raises an error rather than
# MAGIC -- returning empty.
# MAGIC -- SELECT * FROM table_changes('sales', '2026-01-01 00:00:00.000', '2026-12-31 00:00:00.000');
# MAGIC SELECT 'see comment' AS note;

# COMMAND ----------

# Streaming read of the change feed — this is the supported way to propagate
# changes downstream from a table that is not append-only.
cdf_stream = (spark.readStream
    .option("readChangeFeed", "true")
    .option("startingVersion", 0)
    .table("sales"))

print(f"isStreaming = {cdf_stream.isStreaming}")
print(f"CDF adds these columns: {[c for c in cdf_stream.columns if c.startswith('_')]}")

# COMMAND ----------

# MAGIC %md
# MAGIC ```
# MAGIC CDC events ──► BRONZE (append-only) ──► AUTO CDC ──► dim_customer
# MAGIC                                                          │
# MAGIC                                            ⚠️ cannot stream from this
# MAGIC                                                          ▼
# MAGIC                                            ⭐ read its CHANGE FEED
# MAGIC                                                          ▼
# MAGIC                                                   downstream gold
# MAGIC ```

# COMMAND ----------

# MAGIC %md
# MAGIC # §7 — Security & compliance
# MAGIC
# MAGIC → `../07-security-compliance/`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7.1 Anonymization vs pseudonymization ⭐⭐
# MAGIC
# MAGIC | | **Pseudonymization** | **Anonymization** |
# MAGIC |---|---|---|
# MAGIC | Reversible | ⭐ yes, with the key/mapping | ⭐ **no** |
# MAGIC | Still personal data under GDPR | ⭐ **yes** | no |
# MAGIC | Example | hashing, tokenization | generalization, suppression |
# MAGIC
# MAGIC ⭐⭐ **Hashing is pseudonymization, not anonymization** — it still identifies a
# MAGIC person, and an unsalted hash of a small domain (SSNs, emails) is trivially
# MAGIC reversible by brute force. This distinction is heavily tested.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Hashing — pseudonymization. sha2(col, 256) is the standard choice.
# MAGIC -- ⚠️ Unsalted: identical inputs give identical hashes, so it is vulnerable to
# MAGIC -- rainbow tables AND it leaks equality (you can still count distinct people).
# MAGIC SELECT user_id, email, sha2(email, 256) AS email_hash FROM users;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Salting defeats precomputed rainbow tables.
# MAGIC -- ⚠️ In production the salt comes from a secret, never a literal.
# MAGIC SELECT user_id, sha2(concat(email, 'per-table-salt'), 256) AS salted_hash FROM users;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Suppression and partial masking — drop the value or keep only what is needed.
# MAGIC SELECT
# MAGIC   user_id,
# MAGIC   NULL AS ssn,                                             -- fully suppressed
# MAGIC   concat('***-**-', substring(ssn, 8, 4)) AS ssn_last4     -- partial
# MAGIC FROM users;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Generalization — true anonymization: the original value cannot be recovered.
# MAGIC SELECT
# MAGIC   floor(age / 10) * 10            AS age_band,       -- 34 -> 30
# MAGIC   left(postcode, 3)               AS postcode_area,  -- 'SW1A 1AA' -> 'SW1'
# MAGIC   date_trunc('MONTH', birth_date) AS birth_month     -- day removed
# MAGIC FROM users;

# COMMAND ----------

# The same masking logic as a reusable transform — one function, batch or stream.
# ⭐ This is the §1 pattern applied to PII: testable, and identical in both modes.
from pyspark.sql.functions import sha2, concat, substring

def mask_pii(df):
    return (df
        .withColumn("email_hash", sha2(col("email"), 256))
        .withColumn("ssn_last4", concat(lit("***-**-"), substring(col("ssn"), 8, 4)))
        .drop("email", "ssn"))                 # ⭐ suppress the originals

display(spark.table("users").transform(mask_pii))

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐⭐ **Where to mask: transform-time, not read-time.**
# MAGIC
# MAGIC ```
# MAGIC BRONZE   raw PII · tightly restricted · append-only
# MAGIC    │     ⭐ CDF enabled here (no masks at this layer)
# MAGIC    ▼
# MAGIC SILVER   transform-time masking — raw PII does not exist beyond this point
# MAGIC    ▼
# MAGIC GOLD     + ABAC on governed tags for per-audience fidelity
# MAGIC ```
# MAGIC
# MAGIC ⚠️ **Why not column masks alone?** A masked column **cannot be read via CDF**
# MAGIC for incremental downstream processing — so a mask-only design blocks your
# MAGIC incremental pipeline.

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7.2 Purging & retention — ⭐⭐ the three-step erasure
# MAGIC
# MAGIC ```
# MAGIC DELETE FROM t WHERE user_id = 123
# MAGIC      ├─ 1. deletion vector marks the row hidden…
# MAGIC      │     ⚠️ but it is STILL IN THE PARQUET FILE
# MAGIC      ├─ 2. Delta retains HISTORY (30 days default)
# MAGIC      │     ⚠️ time travel can still read the row
# MAGIC      └─ 3. old data files remain in CLOUD STORAGE
# MAGIC            ⚠️ until VACUUM removes them
# MAGIC ```
# MAGIC
# MAGIC ⭐⭐ **`DELETE` alone is NOT GDPR erasure.** The sequence is
# MAGIC **`DELETE` → `REORG ... APPLY (PURGE)` → `VACUUM`.**

# COMMAND ----------

# MAGIC %sql
# MAGIC -- A control table drives deletion, so requests are auditable and replayable
# MAGIC -- rather than being ad-hoc DELETE statements someone ran once.
# MAGIC CREATE TABLE IF NOT EXISTS gdpr_control_table (
# MAGIC   user_id      BIGINT,
# MAGIC   requested_at TIMESTAMP,
# MAGIC   processed_at TIMESTAMP
# MAGIC );
# MAGIC INSERT INTO gdpr_control_table VALUES (3, current_timestamp(), NULL);

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Step 1 — logical delete, driven by the control table.
# MAGIC -- ⭐ Delete from BRONZE FIRST, then propagate downstream. Deleting from gold
# MAGIC -- first means the next pipeline run re-creates the row from bronze.
# MAGIC MERGE INTO users AS t
# MAGIC USING gdpr_control_table AS c
# MAGIC   ON t.user_id = c.user_id
# MAGIC WHEN MATCHED THEN DELETE;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Step 2 — physically rewrite files so deletion vectors are applied.
# MAGIC -- Without this the row is still readable inside the Parquet file.
# MAGIC REORG TABLE users APPLY (PURGE);

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Step 3 — remove the old files from cloud storage.
# MAGIC -- ⚠️ VACUUM only removes files older than the retention threshold
# MAGIC -- (default 7 days), so a same-day VACUUM removes nothing. Lower
# MAGIC -- delta.deletedFileRetentionDuration if erasure must complete sooner.
# MAGIC VACUUM users;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- DRY RUN lists what WOULD be deleted without deleting it. Always run this
# MAGIC -- first on a table you care about.
# MAGIC VACUUM users DRY RUN;

# COMMAND ----------

# MAGIC %md
# MAGIC ⚠️ **Downstream erasure differs by object type:**
# MAGIC
# MAGIC | Object | Deletion behaviour |
# MAGIC |---|---|
# MAGIC | **Materialized view** | ⭐ propagates deletions **automatically** |
# MAGIC | ⚠️ **Streaming table** | **requires explicit handling** — manual delete **plus** `skipChangeCommits`, or a full refresh (⚠️ data-loss risk) |

# COMMAND ----------

# MAGIC %md
# MAGIC ## 7.3 Secrets ⭐

# COMMAND ----------

# MAGIC %md
# MAGIC ```python
# MAGIC # REFERENCE ONLY — needs a scope that exists.
# MAGIC password = dbutils.secrets.get(scope="db_creds", key="jdbc_password")
# MAGIC ```
# MAGIC
# MAGIC ⭐ **Secrets print as `[REDACTED]`** — Databricks redacts any secret value that
# MAGIC reaches cell output.
# MAGIC
# MAGIC ⚠️ **Redaction does not follow the value.** Write a secret into a table, a log
# MAGIC file or a widget and it is stored in the clear. Redaction is a display feature,
# MAGIC not an access control.
# MAGIC
# MAGIC ⭐ **Widgets are for configuration, secrets are for credentials** — never a
# MAGIC widget for a password.

# COMMAND ----------

# List scopes you can see — runs safely and reveals nothing sensitive.
try:
    scopes = dbutils.secrets.listScopes()
    print(f"{len(scopes)} scope(s):", [s.name for s in scopes])
except Exception as e:
    print("no scopes available in this workspace:", type(e).__name__)

# COMMAND ----------

# The correct split: widget for config, secret for credentials.
dbutils.widgets.text("target_env", "dev", "Target environment")
target_env = dbutils.widgets.get("target_env")       # ✅ config -> widget
print(f"env = {target_env}")
# password = dbutils.secrets.get(scope="db_creds", key="pw")   # ✅ credential -> secret

# COMMAND ----------

# MAGIC %md
# MAGIC # §8 — Metadata & discoverability
# MAGIC
# MAGIC → `../08-governance/01-metadata-discoverability.md`

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Comments are the primary discoverability mechanism — they surface in Catalog
# MAGIC -- Explorer and in search.
# MAGIC COMMENT ON TABLE sales IS 'Fact table: one row per sale. Clustered by date+region.';

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Column-level comments, set via ALTER TABLE.
# MAGIC ALTER TABLE sales ALTER COLUMN revenue COMMENT 'Gross revenue, USD, 2dp';

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Tags are key-value metadata. ⭐ They are what ABAC policies bind to, which
# MAGIC -- makes them governance infrastructure, not just documentation.
# MAGIC ALTER TABLE users SET TAGS ('data_classification' = 'pii', 'owner' = 'data-eng');

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Tag a single column — the granularity ABAC needs.
# MAGIC ALTER TABLE users ALTER COLUMN ssn SET TAGS ('pii_type' = 'national_id');

# COMMAND ----------

# MAGIC %sql
# MAGIC -- information_schema is the queryable catalog. ⭐ This is how you find every
# MAGIC -- PII column across a whole catalog rather than checking tables by hand.
# MAGIC SELECT catalog_name, schema_name, table_name, column_name, tag_name, tag_value
# MAGIC FROM information_schema.column_tags
# MAGIC WHERE tag_name = 'pii_type';

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Table-level tags, same idea.
# MAGIC SELECT * FROM information_schema.table_tags;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Columns and their types across the schema — the metadata backbone.
# MAGIC SELECT table_name, column_name, data_type, comment
# MAGIC FROM information_schema.columns
# MAGIC WHERE table_schema = current_schema()
# MAGIC ORDER BY table_name, ordinal_position;

# COMMAND ----------

# MAGIC %md
# MAGIC # §9 — Debugging & deploying
# MAGIC
# MAGIC → `../09-debugging-deploying/01-repairs-overrides.md`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 9.1 Repair runs ⭐
# MAGIC
# MAGIC ⭐⭐ **A repair run re-executes only the FAILED tasks and their dependants** —
# MAGIC successful tasks are not re-run. That is the whole point: a 12-task job that
# MAGIC failed on task 11 costs two tasks to fix, not twelve.
# MAGIC
# MAGIC ```bash
# MAGIC # REFERENCE ONLY — CLI
# MAGIC databricks jobs repair-run <run-id> --rerun-all-failed-tasks
# MAGIC databricks jobs repair-run <run-id> --rerun-tasks task_a,task_b
# MAGIC
# MAGIC # ⭐ Override parameters on the repair — how you fix a bad-parameter run
# MAGIC # without editing the job definition.
# MAGIC databricks jobs repair-run <run-id> \
# MAGIC   --rerun-all-failed-tasks \
# MAGIC   --notebook-params '{"target_date":"2026-03-01"}'
# MAGIC ```
# MAGIC
# MAGIC ⚠️ **Repair history is preserved** — each repair is an attempt within the same
# MAGIC run, not a new run. That is what keeps the audit trail intact.

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ **Parameter precedence, lowest to highest:**
# MAGIC job-level defaults → task-level values → run-time overrides (`run-now`,
# MAGIC repair). Higher always wins.

# COMMAND ----------

# Task values pass data BETWEEN tasks in a job — the supported alternative to
# writing a scratch table just to hand a value downstream.
# ⚠️ Outside a job run, get() has no producing task, so we guard it.
try:
    dbutils.jobs.taskValues.set(key="rows_processed", value=42)
    v = dbutils.jobs.taskValues.get(taskKey="this_task", key="rows_processed",
                                    default=0, debugValue=42)
    print(f"rows_processed = {v}")
except Exception as e:
    print("taskValues need a job context:", type(e).__name__)

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ **`debugValue` is what makes task values testable interactively** — it is
# MAGIC returned when the notebook runs outside a job, so the cell does not fail.

# COMMAND ----------

# MAGIC %md
# MAGIC # §10 — Data modeling
# MAGIC
# MAGIC → `../10-data-modeling/`

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10.1 Liquid clustering vs partitioning vs Z-ORDER ⭐⭐
# MAGIC
# MAGIC | | **Liquid clustering** | **Partitioning** | **Z-ORDER** |
# MAGIC |---|---|---|---|
# MAGIC | Declared | `CLUSTER BY` | `PARTITIONED BY` | `OPTIMIZE ... ZORDER BY` |
# MAGIC | Changeable later | ⭐ **yes** | ❌ requires rewrite | yes |
# MAGIC | Idempotent | ⭐ **yes** | n/a | ⚠️ **no** — re-running redoes work |
# MAGIC | Small-file risk | low | ⚠️ **high on skewed keys** | low |
# MAGIC
# MAGIC ⭐⭐ **Databricks recommends liquid clustering for all new tables.**
# MAGIC Partitioning is now the rare exception — regulatory data residency, or an
# MAGIC external consumer reading the directory layout.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Clustering keys can be CHANGED on an existing table — the key advantage
# MAGIC -- over partitioning, which needs a full rewrite.
# MAGIC ALTER TABLE sales CLUSTER BY (region, sale_date);

# COMMAND ----------

# MAGIC %sql
# MAGIC -- OPTIMIZE compacts small files and applies the clustering layout.
# MAGIC -- ⭐ With liquid clustering you do NOT add ZORDER BY — the CLUSTER BY keys
# MAGIC -- already define the layout, and the two are mutually exclusive.
# MAGIC OPTIMIZE sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- CLUSTER BY AUTO lets Databricks choose the keys from observed query patterns.
# MAGIC -- ALTER TABLE sales CLUSTER BY AUTO;
# MAGIC --
# MAGIC -- Remove clustering entirely:
# MAGIC -- ALTER TABLE sales CLUSTER BY NONE;
# MAGIC DESCRIBE DETAIL sales;

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10.2 `CLONE` — shallow vs deep ⭐⭐

# COMMAND ----------

# MAGIC %sql
# MAGIC -- DEEP CLONE copies data AND metadata — a genuinely independent table.
# MAGIC -- It is the default when neither keyword is given.
# MAGIC CREATE OR REPLACE TABLE sales_deep DEEP CLONE sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- SHALLOW CLONE copies ONLY metadata and points at the source's files.
# MAGIC -- Instant and free — ideal for a test copy of a huge table.
# MAGIC CREATE OR REPLACE TABLE sales_shallow SHALLOW CLONE sales;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Clone at a point in time — how you restore or branch from history.
# MAGIC CREATE OR REPLACE TABLE sales_v0 SHALLOW CLONE sales VERSION AS OF 0;
# MAGIC SELECT count(*) AS rows_at_v0 FROM sales_v0;

# COMMAND ----------

# MAGIC %md
# MAGIC ⚠️⭐⭐ **The shallow-clone trap:**
# MAGIC
# MAGIC ```
# MAGIC SOURCE TABLE                 SHALLOW CLONE
# MAGIC data files  ◄──────────────  metadata only
# MAGIC      │                            │
# MAGIC VACUUM source                     │
# MAGIC      └──────► files gone ──► FileNotFoundException
# MAGIC ```
# MAGIC
# MAGIC **`VACUUM` on the source breaks every shallow clone of it.** Writes to the
# MAGIC clone are independent, but reads of un-modified data still resolve to the
# MAGIC source's files.
# MAGIC
# MAGIC ⚠️ **`CLONE` does not copy Unity Catalog tags** — so ABAC protection bound to
# MAGIC those tags is silently lost on the copy. Re-apply tags after cloning.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Proof that tags did not survive the clone: this returns rows for `users`
# MAGIC -- but nothing for the clones.
# MAGIC SELECT table_name, tag_name, tag_value
# MAGIC FROM information_schema.table_tags
# MAGIC WHERE schema_name = current_schema();

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10.3 Dimensional modeling & SCD Type 2 ⭐⭐
# MAGIC
# MAGIC ```
# MAGIC            dim_date            dim_customer
# MAGIC                │                    │
# MAGIC dim_product ───┼──►  FACT_SALES  ◄──┤
# MAGIC                │      date_key      │
# MAGIC            dim_store  customer_key  │
# MAGIC                       amount   ◄────┴── measures (additive facts)
# MAGIC ```
# MAGIC
# MAGIC ⭐ **`__START_AT` / `__END_AT` are added by `AUTO CDC ... STORED AS SCD TYPE 2`.**
# MAGIC `__END_AT IS NULL` identifies the **current** row.

# COMMAND ----------

# Build an SCD2-shaped dimension by hand so the query patterns are practisable
# without a pipeline. AUTO CDC would generate exactly this shape.
from datetime import date
scd2 = spark.createDataFrame([
    (1, "Ada",   "EU", date(2026, 1, 1), date(2026, 1, 2)),   # superseded
    (1, "Ada L", "EU", date(2026, 1, 2), None),               # current
    (2, "Bo",    "US", date(2026, 1, 1), None),               # current
], "customer_id INT, name STRING, region STRING, __START_AT DATE, __END_AT DATE")
scd2.write.mode("overwrite").saveAsTable("dim_customer_scd2")
display(spark.table("dim_customer_scd2"))

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Current rows only — the most common SCD2 query.
# MAGIC SELECT * FROM dim_customer_scd2 WHERE __END_AT IS NULL;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- State as of a point in time — "as it was on 2026-01-01".
# MAGIC -- ⭐ Note the OR __END_AT IS NULL: without it the current row is excluded.
# MAGIC SELECT * FROM dim_customer_scd2
# MAGIC WHERE DATE'2026-01-01' >= __START_AT
# MAGIC   AND (DATE'2026-01-01' < __END_AT OR __END_AT IS NULL);

# COMMAND ----------

# MAGIC %md
# MAGIC ⚠️⭐⭐ **Joining a fact to an SCD2 dimension on the key alone returns EVERY
# MAGIC version** — silently multiplying your measures. You must also bound by the
# MAGIC validity range.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- WRONG — key-only join. customer 1 has 2 versions, so its sales double.
# MAGIC SELECT count(*) AS row_count_WRONG
# MAGIC FROM sales s JOIN dim_customer_scd2 d ON s.customer_id = d.customer_id;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- RIGHT — bound the join by the validity window so exactly one version matches.
# MAGIC SELECT count(*) AS row_count_RIGHT
# MAGIC FROM sales s
# MAGIC JOIN dim_customer_scd2 d
# MAGIC   ON s.customer_id = d.customer_id
# MAGIC  AND s.sale_date >= d.__START_AT
# MAGIC  AND (s.sale_date < d.__END_AT OR d.__END_AT IS NULL);

# COMMAND ----------

# MAGIC %md
# MAGIC ## 10.4 Catalog operations & ACID ⭐
# MAGIC
# MAGIC ```
# MAGIC METASTORE          Unity Catalog: names, references, privileges
# MAGIC      ▼
# MAGIC TRANSACTION LOG    _delta_log: versions, commits, file lists
# MAGIC      ▼
# MAGIC DATA FILES         Parquet in object storage
# MAGIC ```
# MAGIC
# MAGIC ⭐ **`RENAME TO` changes only the metastore entry** — the storage location and
# MAGIC the data files do not move. That is why renaming is instant regardless of
# MAGIC table size.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Rename is a metadata-only operation.
# MAGIC -- The DROP keeps this cell re-runnable: RENAME TO fails if the target exists.
# MAGIC DROP TABLE IF EXISTS sales_deep_renamed;
# MAGIC ALTER TABLE sales_deep RENAME TO sales_deep_renamed;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- DESCRIBE EXTENDED shows the physical location — unchanged by the rename.
# MAGIC DESCRIBE EXTENDED sales_deep_renamed;

# COMMAND ----------

# MAGIC %md
# MAGIC ⭐ **Optimistic concurrency control.** Delta assumes writers do not conflict,
# MAGIC then validates at commit. Two writers touching **different** files both
# MAGIC succeed; touching the **same** files, the loser retries or fails with a
# MAGIC `ConcurrentModificationException`.
# MAGIC
# MAGIC | Isolation | Meaning |
# MAGIC |---|---|
# MAGIC | **WriteSerializable** (default) | ⭐ writes serializable; reads may see a slightly stale snapshot |
# MAGIC | **Serializable** | strongest; more conflicts |
# MAGIC
# MAGIC ⭐ **Every read gets a consistent snapshot** — a long query is never affected
# MAGIC by concurrent writes.

# COMMAND ----------

# MAGIC %sql
# MAGIC -- Time travel proves the snapshot model: an old version is still readable.
# MAGIC SELECT count(*) AS rows_at_version_0 FROM sales VERSION AS OF 0;

# COMMAND ----------

# MAGIC %sql
# MAGIC -- RESTORE rewinds the table to an earlier version — itself a new commit,
# MAGIC -- so it is auditable and reversible.
# MAGIC -- RESTORE TABLE sales TO VERSION AS OF 0;
# MAGIC SELECT version, operation, operationMetrics FROM (DESCRIBE HISTORY sales) ORDER BY version DESC;

# COMMAND ----------

# MAGIC %md
# MAGIC # §11 — Cleanup
# MAGIC
# MAGIC ⚠️ Commented out by default. Uncomment to drop everything this notebook made.

# COMMAND ----------

# Removes the schema and every object in it, plus the volume.
# spark.sql(f"DROP SCHEMA IF EXISTS {catalog}.{schema} CASCADE")
# print(f"dropped {catalog}.{schema}")
print("cleanup is commented out — uncomment the lines above to run it")

# COMMAND ----------

# MAGIC %md
# MAGIC ## 🔑 The 15 facts most likely to be tested
# MAGIC
# MAGIC 1. ⭐⭐ **`AUTO CDC` requires a Lakeflow pipeline** — not ad-hoc SQL, not OSS SDP
# MAGIC 2. ⭐⭐ **You cannot stream from an `AUTO CDC` target** — read its **change feed**
# MAGIC 3. ⭐⭐ **`AUTO CDC FROM SNAPSHOT` is Python-only** and **incompatible with expectations**
# MAGIC 4. ⭐⭐ **An UPDATE emits TWO CDF rows** — `update_preimage` + `update_postimage`
# MAGIC 5. ⭐⭐ **`DELETE` ≠ erasure.** `DELETE` → `REORG APPLY (PURGE)` → `VACUUM`
# MAGIC 6. ⭐⭐ **Hashing is pseudonymization** — still personal data under GDPR
# MAGIC 7. ⭐⭐ **Masked columns cannot be read via CDF** — mask at transform time instead
# MAGIC 8. ⭐⭐ **`VACUUM` on a source breaks every shallow clone of it**
# MAGIC 9. ⭐⭐ **`CLONE` does not copy UC tags** — ABAC protection is lost
# MAGIC 10. ⭐⭐ **SCD2 joins need the validity range**, or measures multiply
# MAGIC 11. ⭐⭐ **Streaming Delta sources must be append-only** — `skipChangeCommits` ignores changes
# MAGIC 12. ⭐⭐ **MVs propagate deletes automatically; streaming tables do not**
# MAGIC 13. ⭐ **Liquid clustering for all new tables**; keys are changeable, Z-ORDER is not idempotent
# MAGIC 14. ⭐ **Repair re-runs only failed tasks + dependants**, preserving run history
# MAGIC 15. ⭐ **D2D needs the recipient's metastore ID; D2O uses a token and cannot share views**

# Databricks notebook source
# MAGIC %md
# MAGIC # PySpark Reference — Databricks DE Associate
# MAGIC
# MAGIC Every PySpark command the exam touches, with a comment on each explaining what it does.
# MAGIC **Runnable top to bottom** — section 0 creates its own data.
# MAGIC
# MAGIC | § | Topic | § | Topic |
# MAGIC |---|---|---|---|
# MAGIC | 0 | Setup & sample data | 12 | Complex types: arrays, structs, JSON, maps |
# MAGIC | 1 | Reading data | 13 | String & date functions |
# MAGIC | 2 | Writing data | 14 | Conditionals |
# MAGIC | 3 | Inspecting a DataFrame | 15 | UDFs |
# MAGIC | 4 | Columns | 16 | Auto Loader (`cloudFiles`) |
# MAGIC | 5 | Filtering rows | 17 | Structured Streaming |
# MAGIC | 6 | Nulls (`.na`) | 18 | Delta operations |
# MAGIC | 7 | Deduplication | 19 | ⚠️ Declarative pipelines — REFERENCE ONLY |
# MAGIC | 8 | Aggregations | 20 | Spark config & tuning |
# MAGIC | 9 | Joins & set operations | 21 | `dbutils` |
# MAGIC | 10 | Sorting & limiting | 22 | Cleanup |
# MAGIC | 11 | Window functions | | |
# MAGIC
# MAGIC ⚠️ **Not tested against a live workspace.** Expect small fixes on first run.

# COMMAND ----------

# MAGIC %md ## 0 — Setup & sample data

# COMMAND ----------

# Widgets make the notebook configurable without editing cells.
# Job tasks pass parameters into notebooks through exactly this mechanism.
dbutils.widgets.text("catalog", "main", "Catalog")
dbutils.widgets.text("schema", "pyspark_ref", "Schema")
dbutils.widgets.text("principal", "", "Principal for GRANT demos (optional)")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

print(f"Using {CATALOG}.{SCHEMA}")

# COMMAND ----------

# Create the schema and a volume to hold sample files.
# A VOLUME stores NON-TABULAR data (files) under Unity Catalog governance.
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
spark.sql(f"CREATE VOLUME IF NOT EXISTS {CATALOG}.{SCHEMA}.files")

BASE = f"/Volumes/{CATALOG}/{SCHEMA}/files"
print(f"Volume path: {BASE}")

# COMMAND ----------

import json, os, shutil

# Write sample JSON files. Deliberately includes:
#   - a nested struct        (address)
#   - an array               (tags)
#   - nulls                  (email on one row)
#   - a type mismatch        (amount = "N/A" on one row -> lands in _rescued_data)
orders = [
    {"order_id": 1, "customer": "C001", "email": "a@x.com", "amount": 250.0,
     "region": "US", "tags": ["priority", "gift"],
     "address": {"city": "Boston", "zip": "02108"}, "order_date": "2026-01-05"},
    {"order_id": 2, "customer": "C002", "email": None, "amount": 125.5,
     "region": "EU", "tags": ["standard"],
     "address": {"city": "Berlin", "zip": "10115"}, "order_date": "2026-01-05"},
    {"order_id": 3, "customer": "C001", "email": "a@x.com", "amount": 940.25,
     "region": "US", "tags": [],
     "address": {"city": "Boston", "zip": "02108"}, "order_date": "2026-01-06"},
    {"order_id": 4, "customer": "C003", "email": "c@x.com", "amount": "N/A",
     "region": "APAC", "tags": ["priority"],
     "address": {"city": "Tokyo", "zip": "100-0001"}, "order_date": "2026-01-06"},
    {"order_id": 3, "customer": "C001", "email": "a@x.com", "amount": 940.25,
     "region": "US", "tags": [],
     "address": {"city": "Boston", "zip": "02108"}, "order_date": "2026-01-06"},
]

os.makedirs(f"{BASE}/json", exist_ok=True)
os.makedirs(f"{BASE}/csv", exist_ok=True)

# JSON Lines — one object per line, which is what Spark expects by default.
with open(f"{BASE}/json/orders.json", "w") as f:
    for r in orders:
        f.write(json.dumps(r) + "\n")

# CSV with a header row.
with open(f"{BASE}/csv/orders.csv", "w") as f:
    f.write("order_id,customer,amount,region,order_date\n")
    f.write("101,C001,199.00,US,2026-02-01\n")
    f.write("102,C002,49.95,EU,2026-02-01\n")
    f.write("103,C003,1250.00,US,2026-02-02\n")

print("sample files written")

# COMMAND ----------

# MAGIC %md ## 1 — Reading data
# MAGIC → [`../02-ingestion/`](../02-ingestion/)

# COMMAND ----------

# Read a managed/registered table by its three-level name.
# df = spark.table(f"{CATALOG}.{SCHEMA}.orders")

# Read JSON. inferSchema is implicit for JSON; Spark samples the file to infer types.
df_json = spark.read.format("json").load(f"{BASE}/json")

# Read CSV. header=True uses row 1 as column names; without inferSchema every column is STRING.
df_csv = (spark.read
    .format("csv")
    .option("header", True)          # first row is the header
    .option("inferSchema", True)     # scan the data to infer types (extra pass over the file)
    .option("sep", ",")              # delimiter
    .load(f"{BASE}/csv"))

display(df_csv)

# COMMAND ----------

# Shorthand readers — equivalent to .format(...).load(...)
df_csv2 = spark.read.csv(f"{BASE}/csv", header=True, inferSchema=True)
df_json2 = spark.read.json(f"{BASE}/json")
# df_parquet = spark.read.parquet("/path")
# df_delta   = spark.read.format("delta").load("/path")

# COMMAND ----------

# Supply a schema instead of inferring it. Faster (no inference pass) and stable
# against source changes. DDL string form is the most readable.
schema_ddl = "order_id INT, customer STRING, amount DOUBLE, region STRING, order_date DATE"
df_typed = spark.read.csv(f"{BASE}/csv", header=True, schema=schema_ddl)
df_typed.printSchema()

# COMMAND ----------

from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DoubleType, DateType

# The same schema built programmatically. Use this when the schema is generated
# or when you need nullability control (the third argument).
schema_struct = StructType([
    StructField("order_id", IntegerType(), True),
    StructField("customer", StringType(), True),
    StructField("amount", DoubleType(), True),
    StructField("region", StringType(), True),
    StructField("order_date", DateType(), True),
])
df_typed2 = spark.read.csv(f"{BASE}/csv", header=True, schema=schema_struct)

# COMMAND ----------

# Malformed-record handling. mode controls what happens to rows that don't parse:
#   PERMISSIVE     (default) nulls the bad fields, keeps the row, stores the raw
#                  text in the column named by columnNameOfCorruptRecord
#   DROPMALFORMED  silently drops bad rows
#   FAILFAST       throws on the first bad row
df_permissive = (spark.read
    .option("header", True)
    .option("mode", "PERMISSIVE")
    .option("columnNameOfCorruptRecord", "_corrupt_record")
    .schema(schema_ddl + ", _corrupt_record STRING")
    .csv(f"{BASE}/csv"))

# badRecordsPath writes rejected rows to a path instead of discarding them.
# .option("badRecordsPath", f"{BASE}/bad_records")

# COMMAND ----------

# Read files as raw bytes — the entry point for UNSTRUCTURED data (images, PDFs, audio).
# Produces columns: path, modificationTime, length, content (binary).
df_binary = spark.read.format("binaryFile").load(f"{BASE}/json")
display(df_binary.select("path", "modificationTime", "length"))

# COMMAND ----------

# _metadata is a hidden column on every file-based source. It must be selected
# EXPLICITLY — it never appears in SELECT *.
display(df_json.select("order_id", "_metadata.file_path", "_metadata.file_size"))

# COMMAND ----------

# MAGIC %md ## 2 — Writing data

# COMMAND ----------

# Write a DataFrame as a managed Delta table.
# Delta is the default format — USING/format("delta") is implicit.
(df_csv.write
    .mode("overwrite")               # replace table contents
    .saveAsTable(f"{CATALOG}.{SCHEMA}.orders_csv"))

# The four save modes:
#   errorifexists (default) — fail if the table exists
#   append                  — add rows
#   overwrite               — replace contents
#   ignore                  — silently do nothing if it exists

# COMMAND ----------

# Write with options.
(df_csv.write
    .mode("overwrite")
    .option("overwriteSchema", "true")   # allow the schema to change on overwrite
    .option("mergeSchema", "true")       # allow NEW columns to be added on append
    .clusterBy("region")                 # liquid clustering — preferred over partitionBy
    .saveAsTable(f"{CATALOG}.{SCHEMA}.orders_clustered"))

# partitionBy still exists but liquid clustering is recommended for new tables:
# .partitionBy("region")

# COMMAND ----------

# Write to a path rather than the metastore (creates files, not a registered table).
(df_csv.write
    .format("parquet")
    .mode("overwrite")
    .save(f"{BASE}/parquet_out"))

# insertInto writes to an EXISTING table and matches columns BY POSITION,
# whereas saveAsTable matches by name. A frequent source of silently wrong data.
# df.write.insertInto(f"{CATALOG}.{SCHEMA}.orders_csv")

# COMMAND ----------

# MAGIC %md ## 3 — Inspecting a DataFrame

# COMMAND ----------

# Print the schema as a tree — the quickest way to see nested structures.
df_json.printSchema()

# COMMAND ----------

# Column names and (name, type) pairs as Python objects.
print("columns:", df_json.columns)
print("dtypes :", df_json.dtypes)

# count() is an ACTION — it triggers execution and returns a Python int.
print("rows   :", df_json.count())

# COMMAND ----------

# summary() returns count, mean, stddev, min, 25%, 50%, 75%, max.
# describe() returns the same MINUS the percentiles — that is the whole difference.
display(df_csv.summary())
display(df_csv.describe())

# summary() also accepts specific statistics:
display(df_csv.summary("count", "mean", "max"))

# COMMAND ----------

# explain() shows the physical plan — where you confirm join strategy
# (BroadcastHashJoin vs SortMergeJoin) and whether filters were pushed down.
df_csv.filter("amount > 100").explain()

# explain(True) additionally prints parsed, analyzed and optimized logical plans.
# df_csv.explain(True)

# COMMAND ----------

# Display options. show() prints text; display() is the Databricks renderer.
df_csv.show(5, truncate=False)
display(df_csv.limit(5))

# Actions that pull data to the DRIVER — a driver-OOM risk on large DataFrames.
print(df_csv.first())      # one Row
print(df_csv.head(2))      # list of Rows
print(df_csv.take(2))      # list of Rows
# df_csv.collect()         # EVERY row to the driver — avoid on large data

# COMMAND ----------

# MAGIC %md ## 4 — Columns
# MAGIC → [`../03-transformation/02-dataframe-basics.md`](../03-transformation/02-dataframe-basics.md)

# COMMAND ----------

from pyspark.sql.functions import col, lit, expr

# Three equivalent ways to select columns.
df_csv.select("order_id", "amount")                        # by name
df_csv.select(col("order_id"), col("amount"))              # Column objects
df_csv.selectExpr("order_id", "amount * 1.1 AS with_tax")  # SQL expressions

display(df_csv.selectExpr("order_id", "round(amount * 1.1, 2) AS with_tax"))

# COMMAND ----------

# withColumn adds a column — or REPLACES it if the name already exists.
df1 = df_csv.withColumn("amount_usd", col("amount") * 1.0)

# withColumns adds several at once; more efficient than chaining withColumn.
df2 = df_csv.withColumns({
    "amount_with_tax": col("amount") * 1.1,
    "source": lit("csv"),                    # lit() creates a constant column
})

# Rename one column, or several via a dict.
df3 = df2.withColumnRenamed("amount", "amount_net")
df4 = df2.withColumnsRenamed({"amount": "amount_net", "region": "region_code"})

# drop accepts multiple names.
df5 = df2.drop("source", "amount_with_tax")

display(df2)

# COMMAND ----------

# Casting. Both forms are equivalent; the string form is usually more readable.
from pyspark.sql.types import DecimalType

df_cast = (df_csv
    .withColumn("order_id", col("order_id").cast("bigint"))
    .withColumn("amount", col("amount").cast(DecimalType(12, 2)))
    .withColumn("order_date", col("order_date").cast("date")))

df_cast.printSchema()

# ANSI mode is ON by default on serverless, so a failed cast ERRORS.
# try_cast returns NULL instead of failing.
display(df_csv.selectExpr("try_cast(region AS INT) AS region_as_int"))

# COMMAND ----------

# MAGIC %md ## 5 — Filtering rows

# COMMAND ----------

# filter() and where() are IDENTICAL — where is the SQL-friendly alias.
df_csv.filter(col("amount") > 100)
df_csv.where(col("amount") > 100)
df_csv.filter("amount > 100")           # SQL string form

# Multiple conditions use & | ~ (NOT Python's and/or/not),
# and EACH condition must be parenthesized because of operator precedence.
display(df_csv.filter((col("region") == "US") & (col("amount") > 100)))
display(df_csv.filter((col("region") == "EU") | (col("amount") > 1000)))
display(df_csv.filter(~(col("region") == "US")))

# COMMAND ----------

# Common column predicates.
display(df_csv.filter(col("region").isin("US", "EU")))          # value in a list
display(df_csv.filter(col("amount").between(100, 1000)))        # inclusive range
display(df_csv.filter(col("customer").like("C00%")))            # SQL LIKE
display(df_csv.filter(col("customer").rlike("^C0[0-9]+$")))     # regex
display(df_csv.filter(col("customer").startswith("C")))
display(df_csv.filter(col("customer").endswith("1")))
display(df_csv.filter(col("customer").contains("00")))

# Null checks — never use == None.
display(df_json.filter(col("email").isNull()))
display(df_json.filter(col("email").isNotNull()))

# COMMAND ----------

# MAGIC %md ## 6 — Nulls (`.na`)
# MAGIC → [`../03-transformation/01-cleaning-silver.md`](../03-transformation/01-cleaning-silver.md)

# COMMAND ----------

# na.drop removes rows containing nulls.
#   how="any" (default) — drop if ANY column is null
#   how="all"           — drop only if ALL columns are null
#   thresh=n            — keep rows with at least n non-null values
#   subset=[...]        — only consider these columns
display(df_json.na.drop())                                # any column null -> dropped
display(df_json.na.drop(how="all"))
display(df_json.na.drop(subset=["email"]))                # only email matters
display(df_json.na.drop(thresh=6))

# COMMAND ----------

# na.fill substitutes a value for nulls.
display(df_json.na.fill("UNKNOWN", subset=["email"]))     # one column
display(df_json.na.fill({"email": "UNKNOWN", "region": "N/A"}))   # per-column dict

# na.replace swaps specific values (not only nulls).
display(df_json.na.replace(["US"], ["USA"], subset=["region"]))

# COMMAND ----------

from pyspark.sql.functions import coalesce, when, isnan, nanvl

# coalesce returns the first NON-NULL argument — the SQL workhorse for null filling.
display(df_json.select("order_id", coalesce(col("email"), lit("no-email")).alias("email")))

# nvl / ifnull are SQL equivalents available through expr.
display(df_json.selectExpr("order_id", "nvl(email, 'no-email') AS email"))

# COMMAND ----------

# MAGIC %md ## 7 — Deduplication
# MAGIC → [`../03-transformation/05-dedup-aggregation.md`](../03-transformation/05-dedup-aggregation.md)

# COMMAND ----------

# distinct() compares ALL columns — it cannot take a subset.
print("raw rows      :", df_json.count())
print("distinct rows :", df_json.distinct().count())

# dropDuplicates() with no arguments is identical to distinct().
print("dropDuplicates:", df_json.dropDuplicates().count())

# dropDuplicates(subset) considers ONLY the listed columns.
# THIS is the difference between the two methods.
print("by order_id   :", df_json.dropDuplicates(["order_id"]).count())

# WARNING: which duplicate survives is NOT deterministic.
# Use a window function when it matters — see section 11.

# COMMAND ----------

# MAGIC %md ## 8 — Aggregations

# COMMAND ----------

from pyspark.sql.functions import (
    count, countDistinct, approx_count_distinct, sum as _sum, avg, mean,
    min as _min, max as _max, first, last, collect_list, collect_set,
    stddev, variance, round as _round,
)

# groupBy + agg is the standard aggregation shape. Alias every output.
display(df_csv.groupBy("region").agg(
    count("*").alias("n_rows"),                    # counts ALL rows INCLUDING nulls
    count("amount").alias("n_non_null_amounts"),   # counts NON-NULL values only
    _sum("amount").alias("total"),
    avg("amount").alias("mean_amount"),            # avg and mean are aliases; both ignore nulls
    _min("amount").alias("min_amount"),
    _max("amount").alias("max_amount"),
))

# COMMAND ----------

# Distinct counting.
#   countDistinct        — EXACT, requires a shuffle, expensive on high cardinality
#   approx_count_distinct — HyperLogLog, far faster/cheaper, rsd defaults to ~5%
display(df_csv.agg(
    countDistinct("customer").alias("exact_customers"),
    approx_count_distinct("customer").alias("approx_customers"),
    approx_count_distinct("customer", 0.02).alias("approx_2pct_error"),
))

# COMMAND ----------

# collect_list keeps duplicates; collect_set removes them.
display(df_csv.groupBy("region").agg(
    collect_list("customer").alias("all_customers"),
    collect_set("customer").alias("unique_customers"),
    first("order_date").alias("first_date"),
    last("order_date").alias("last_date"),
    stddev("amount").alias("sd"),
))

# COMMAND ----------

# Multi-key grouping, and grouping with a filter afterwards (HAVING equivalent).
display(df_csv.groupBy("region", "order_date").agg(_sum("amount").alias("total")))
display(df_csv.groupBy("region").agg(_sum("amount").alias("total")).filter(col("total") > 200))

# COMMAND ----------

# pivot turns distinct values of a column into columns.
display(df_csv.groupBy("order_date").pivot("region").agg(_sum("amount")))

# rollup produces subtotals plus a grand total; cube produces every combination.
display(df_csv.rollup("region", "order_date").agg(_sum("amount").alias("total")))
display(df_csv.cube("region").agg(_sum("amount").alias("total")))

# COMMAND ----------

# MAGIC %md ## 9 — Joins & set operations
# MAGIC → [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

# COMMAND ----------

customers = spark.createDataFrame(
    [("C001", "Acme", "US"), ("C002", "Beta", "EU"), ("C099", "Ghost", "APAC")],
    "customer STRING, name STRING, home_region STRING")

# INNER (the default) — only rows matching on both sides.
display(df_csv.join(customers, on="customer", how="inner"))

# Passing a LIST of column names deduplicates the join column in the output.
# An explicit boolean condition keeps BOTH copies, causing ambiguous-column errors.
display(df_csv.join(customers, on=[df_csv.customer == customers.customer], how="inner"))

# COMMAND ----------

# All join types.
display(df_csv.join(customers, "customer", "left"))        # all left rows + matches
display(df_csv.join(customers, "customer", "right"))       # all right rows + matches
display(df_csv.join(customers, "customer", "outer"))       # everything from both
display(df_csv.join(customers, "customer", "left_semi"))   # left rows THAT match; LEFT COLUMNS ONLY, no duplication
display(df_csv.join(customers, "customer", "left_anti"))   # left rows with NO match — finds missing records
display(df_csv.crossJoin(customers))                       # Cartesian product

# COMMAND ----------

from pyspark.sql.functions import broadcast

# Broadcast join: ship the small table to every executor so the LARGE side
# never shuffles. Automatic under spark.sql.autoBroadcastJoinThreshold (10 MB),
# or force it with the hint.
display(df_csv.join(broadcast(customers), "customer"))

# COMMAND ----------

more_orders = spark.createDataFrame(
    [(104, "C004", 75.0, "EU", "2026-02-03")],
    "order_id INT, customer STRING, amount DOUBLE, region STRING, order_date STRING")

# union() matches columns BY POSITION and KEEPS DUPLICATES — it behaves like
# SQL's UNION ALL, not SQL's UNION. To deduplicate, chain .distinct().
display(df_csv.union(more_orders))
display(df_csv.union(more_orders).distinct())

# unionByName matches BY NAME; allowMissingColumns fills absent columns with null.
display(df_csv.unionByName(more_orders))
# display(df_csv.unionByName(other_df, allowMissingColumns=True))

# Set operations.
# display(df_a.intersect(df_b))   # rows in both, deduplicated
# display(df_a.exceptAll(df_b))   # rows in a not in b, keeping duplicates
# display(df_a.subtract(df_b))    # rows in a not in b, deduplicated

# COMMAND ----------

# MAGIC %md ## 10 — Sorting & limiting

# COMMAND ----------

from pyspark.sql.functions import asc, desc

# orderBy and sort are identical.
display(df_csv.orderBy("amount"))                       # ascending by default
display(df_csv.orderBy(col("amount").desc()))
display(df_csv.sort(desc("amount"), asc("customer")))   # multiple keys

# Explicit null ordering.
display(df_json.orderBy(col("email").asc_nulls_first()))
display(df_json.orderBy(col("email").desc_nulls_last()))

# limit() is a TRANSFORMATION returning a DataFrame;
# take()/head() are ACTIONS returning Python lists.
display(df_csv.orderBy(desc("amount")).limit(2))

# COMMAND ----------

# MAGIC %md ## 11 — Window functions

# COMMAND ----------

from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, rank, dense_rank, lag, lead, ntile

# A window has three parts: partitionBy (reset per group), orderBy, and a frame.
w = Window.partitionBy("region").orderBy(col("amount").desc())

display(df_csv
    .withColumn("row_number", row_number().over(w))   # always unique: 1,2,3,4
    .withColumn("rank", rank().over(w))               # ties share, then SKIP: 1,2,2,4
    .withColumn("dense_rank", dense_rank().over(w))   # ties share, NO skip: 1,2,2,3
    .withColumn("quartile", ntile(4).over(w)))

# COMMAND ----------

# THE deduplication pattern: keep exactly one row per key, deterministically.
# dropDuplicates cannot control WHICH row survives; this can.
w_dedup = Window.partitionBy("order_id").orderBy(col("order_date").desc())

display(df_json
    .withColumn("rn", row_number().over(w_dedup))
    .filter(col("rn") == 1)
    .drop("rn"))

# COMMAND ----------

# lag/lead reach to the previous/next row — period-over-period and gap detection.
w_time = Window.partitionBy("region").orderBy("order_date")

display(df_csv
    .withColumn("prev_amount", lag("amount", 1).over(w_time))
    .withColumn("next_amount", lead("amount", 1).over(w_time))
    .withColumn("delta", col("amount") - lag("amount", 1).over(w_time)))

# COMMAND ----------

# Frames control which rows an aggregate window sees.
# WARNING: with an orderBy the default frame is unboundedPreceding -> currentRow
# (a RUNNING total). WITHOUT an orderBy it is the whole partition.
# Adding an orderBy to a sum() window silently changes the result.
w_running = Window.partitionBy("region").orderBy("order_date") \
                  .rowsBetween(Window.unboundedPreceding, Window.currentRow)
w_whole = Window.partitionBy("region") \
                .rowsBetween(Window.unboundedPreceding, Window.unboundedFollowing)

display(df_csv
    .withColumn("running_total", _sum("amount").over(w_running))
    .withColumn("region_total", _sum("amount").over(w_whole)))

# rowsBetween counts PHYSICAL ROWS; rangeBetween counts ORDERING-COLUMN VALUES
# (so tied values count as one unit). rangeBetween is the default.

# COMMAND ----------

# MAGIC %md ## 12 — Complex types: arrays, structs, JSON, maps
# MAGIC → [`../03-transformation/04-columns-rows-arrays.md`](../03-transformation/04-columns-rows-arrays.md)

# COMMAND ----------

from pyspark.sql.functions import (
    explode, explode_outer, posexplode, split, size, array_contains,
    array_distinct, sort_array, element_at, slice as _slice, flatten,
    arrays_zip, array, struct, concat_ws,
)

# explode: one row per array element. The output column is named "col" by default.
# CRITICAL: explode produces NO ROWS for a NULL or EMPTY array — the row disappears.
display(df_json.select("order_id", explode("tags").alias("tag")))

# explode_outer keeps the row, emitting NULL for the element.
display(df_json.select("order_id", explode_outer("tags").alias("tag")))

# posexplode also returns the element's position.
display(df_json.select("order_id", posexplode("tags").alias("pos", "tag")))

# COMMAND ----------

# Array functions.
display(df_json.select(
    "order_id",
    size("tags").alias("n_tags"),                       # -1 for null, 0 for empty
    array_contains("tags", "priority").alias("is_priority"),
    sort_array("tags").alias("sorted"),
    array_distinct("tags").alias("deduped"),
    element_at("tags", 1).alias("first_tag_1based"),    # element_at is 1-BASED
    col("tags")[0].alias("first_tag_0based"),           # subscript is 0-BASED
))

# COMMAND ----------

# split turns a string into an ARRAY. Index it with [0] (0-based) or getItem(0).
names = spark.createDataFrame([("Ada Lovelace",), ("Alan Turing",)], "full_name STRING")
display(names.select(
    split("full_name", " ").alias("parts"),
    split("full_name", " ").getItem(0).alias("first"),
    split("full_name", " ")[1].alias("last"),
))

# COMMAND ----------

# Structs: access nested fields with dot notation.
display(df_json.select("order_id", "address.city", "address.zip"))

# address.* flattens every field of the struct.
display(df_json.select("order_id", "address.*"))

# struct() builds one.
display(df_csv.select("order_id", struct("region", "amount").alias("info")))

# COMMAND ----------

from pyspark.sql.functions import from_json, to_json, schema_of_json, get_json_object

# Parse a JSON STRING column into a struct using a DDL schema.
raw = spark.createDataFrame([('{"a": 1, "b": {"c": "x"}}',)], "payload STRING")
display(raw.select(from_json("payload", "a INT, b STRUCT<c: STRING>").alias("parsed")))

# Serialize back to a JSON string.
display(df_json.select("order_id", to_json(col("address")).alias("address_json")))

# Extract a single value without parsing the whole document.
display(raw.select(get_json_object("payload", "$.b.c").alias("c")))

# COMMAND ----------

from pyspark.sql.functions import create_map, map_keys, map_values, transform, filter as _filter, aggregate, exists

# Maps.
m = df_csv.select("order_id", create_map(lit("region"), col("region")).alias("m"))
display(m.select("order_id", map_keys("m"), map_values("m")))

# HIGHER-ORDER FUNCTIONS operate on arrays WITHOUT exploding them —
# so you keep one row per record.
display(df_json.select(
    "order_id",
    transform("tags", lambda t: concat_ws("", lit("#"), t)).alias("hashtagged"),
    _filter("tags", lambda t: t != "gift").alias("no_gift"),
    exists("tags", lambda t: t == "priority").alias("has_priority"),
))

# aggregate folds an array to a scalar: (array, initial_value, merge_function)
nums = spark.createDataFrame([([1, 2, 3],)], "xs ARRAY<INT>")
display(nums.select(aggregate("xs", lit(0), lambda acc, x: acc + x).alias("total")))

# COMMAND ----------

# MAGIC %md ## 13 — String & date functions

# COMMAND ----------

from pyspark.sql.functions import (
    upper, lower, initcap, trim, ltrim, rtrim, length, substring,
    regexp_replace, regexp_extract, lpad, rpad, translate, concat,
)

display(df_csv.select(
    upper("region").alias("upper"),
    lower("region").alias("lower"),
    initcap("customer").alias("initcap"),
    trim(lit("  padded  ")).alias("trimmed"),
    length("customer").alias("len"),
    substring("customer", 1, 2).alias("first_two"),         # 1-based start, length
    concat_ws("-", "region", "customer").alias("joined"),   # skips nulls
    regexp_replace("customer", r"\d+", "#").alias("digits_masked"),
    regexp_extract("customer", r"C(\d+)", 1).alias("numeric_part"),  # group 1
    lpad("customer", 8, "0").alias("padded"),
))

# COMMAND ----------

from pyspark.sql.functions import (
    current_date, current_timestamp, to_date, to_timestamp, date_add, date_sub,
    datediff, months_between, date_trunc, date_format, year, month, dayofmonth,
    dayofweek, unix_timestamp, from_unixtime,
)

display(df_csv.select(
    current_date().alias("today"),
    current_timestamp().alias("now"),
    to_date("order_date").alias("as_date"),                  # string -> DATE
    to_date(lit("05/01/2026"), "dd/MM/yyyy").alias("custom_format"),
    date_add(to_date("order_date"), 7).alias("plus_7_days"),
    date_sub(to_date("order_date"), 7).alias("minus_7_days"),
    datediff(current_date(), to_date("order_date")).alias("days_ago"),
    date_trunc("MONTH", to_date("order_date")).alias("month_start"),
    date_format(to_date("order_date"), "yyyy-MM").alias("year_month"),
    year(to_date("order_date")).alias("yr"),
    month(to_date("order_date")).alias("mo"),
))

# COMMAND ----------

# MAGIC %md ## 14 — Conditionals

# COMMAND ----------

from pyspark.sql.functions import greatest, least

# when/otherwise is the CASE WHEN equivalent. Chain .when() for multiple branches;
# without .otherwise() unmatched rows get NULL.
display(df_csv.withColumn("size_band",
    when(col("amount") < 100, "small")
    .when(col("amount") < 1000, "medium")
    .otherwise("large")))

# greatest/least compare across COLUMNS (row-wise), unlike max/min which
# aggregate down a column.
display(df_csv.select(greatest(col("amount"), lit(500)).alias("at_least_500")))
display(df_csv.select(least(col("amount"), lit(500)).alias("capped_at_500")))

# COMMAND ----------

# MAGIC %md ## 15 — UDFs
# MAGIC ⚠️ Photon does NOT accelerate UDFs — a single UDF drops the stage back to
# MAGIC the Spark runtime. On serverless, UDFs are capped at 1 GB and have NO internet.
# MAGIC Prefer: built-in function → SQL UDF → Pandas UDF → Python UDF.

# COMMAND ----------

from pyspark.sql.functions import udf
from pyspark.sql.types import StringType

# Python UDF — executes ROW AT A TIME, serializing each row across the
# JVM/Python boundary. Correct but slow.
@udf(returnType=StringType())
def mask_email_py(email):
    if email is None:
        return None
    user, _, domain = email.partition("@")
    return f"{user[0]}***@{domain}"

display(df_json.select("order_id", "email", mask_email_py("email").alias("masked")))

# COMMAND ----------

import pandas as pd
from pyspark.sql.functions import pandas_udf

# Pandas UDF — executes a BATCH at a time via Apache Arrow. Much faster.
# The signature is the tell: pd.Series -> pd.Series, not scalar -> scalar.
@pandas_udf("string")
def mask_email_vectorized(emails: pd.Series) -> pd.Series:
    return emails.str.replace(r"(?<=.).*?(?=@)", "***", regex=True)

display(df_json.select("order_id", "email", mask_email_vectorized("email").alias("masked")))

# COMMAND ----------

from typing import Iterator

# Iterator variant — initialise ONCE PER PARTITION rather than per batch.
# The right shape for loading an ML model or opening a connection.
@pandas_udf("double")
def times_two(batches: Iterator[pd.Series]) -> Iterator[pd.Series]:
    # expensive_setup = load_model()      # runs once per partition
    for batch in batches:
        yield batch * 2

display(df_csv.select("amount", times_two("amount").alias("doubled")))

# COMMAND ----------

# Register a UDF for use in SQL / expr().
spark.udf.register("mask_email_sql", mask_email_py)
display(df_json.selectExpr("order_id", "mask_email_sql(email) AS masked"))

# COMMAND ----------

# MAGIC %md ## 16 — Auto Loader (`cloudFiles`)
# MAGIC → [`../02-ingestion/02-auto-loader.md`](../02-ingestion/02-auto-loader.md)

# COMMAND ----------

# Auto Loader incrementally processes NEW files as they arrive.
# Three things every stream needs:
#   1. cloudFiles.format         what the files are
#   2. cloudFiles.schemaLocation where the inferred schema lives   (read side)
#   3. checkpointLocation        where ingestion state lives       (write side)
#
# Keep checkpoints OUT of the data path and away from any cloud lifecycle policy —
# losing the checkpoint means reprocessing everything.
CHECKPOINT = f"{BASE}/_checkpoints/autoloader"
SCHEMA_LOC = f"{BASE}/_schemas/autoloader"

al_stream = (spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)

    # DEFAULT IS false — untyped formats (JSON/CSV/XML) otherwise infer as STRING.
    # Note read_files defaults this to TRUE. Same idea, opposite defaults.
    .option("cloudFiles.inferColumnTypes", "true")

    # Schema evolution modes:
    #   addNewColumns (default when no schema given) — adds the column, then FAILS
    #                 the stream with UnknownFieldException; a restart resumes
    #   addNewColumnsWithTypeWidening — also widens compatible types (int -> long)
    #   rescue        — never evolves; new columns go to _rescued_data
    #   failOnNewColumns — permanent failure, manual intervention required
    #   none          — ignores new columns (default when a schema IS provided)
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")

    # Override specific inferred types without declaring a full schema.
    # Works on nested fields too, e.g. "address.zip STRING".
    .option("cloudFiles.schemaHints", "amount DOUBLE, order_date DATE")

    # Batch sizing. maxFilesPerTrigger defaults to 1000 and is a HARD limit;
    # maxBytesPerTrigger is a SOFT limit that can be exceeded.
    .option("cloudFiles.maxFilesPerTrigger", 1000)
    # .option("cloudFiles.maxBytesPerTrigger", "10g")

    # Whether files already present are processed (default true).
    .option("cloudFiles.includeExistingFiles", "true")

    # Default false => exactly-once, tracked BY FILE PATH.
    # Setting true switches detection to last-modified timestamps and you must
    # handle duplicates yourself.
    .option("cloudFiles.allowOverwrites", "false")

    # File discovery. Directory listing is the default and needs only read
    # access. File notification (SNS + SQS on AWS) scales to millions of files
    # per hour and avoids high LIST costs, but needs broader IAM permissions.
    # .option("cloudFiles.useNotifications", "true")

    # Archive or delete files after processing (DBR 16.4 LTS+).
    # .option("cloudFiles.cleanSource", "MOVE")

    .load(f"{BASE}/json"))

# COMMAND ----------

from pyspark.sql.functions import current_timestamp

# Add provenance columns, then write with Trigger.AvailableNow —
# "batch mode": process everything available, then STOP.
# On serverless this is effectively the only trigger available.
al_query = (al_stream
    .withColumn("_source_file", col("_metadata.file_path"))
    .withColumn("_ingested_at", current_timestamp())
    .writeStream
    .option("checkpointLocation", CHECKPOINT)
    .option("mergeSchema", "true")
    .trigger(availableNow=True)
    .toTable(f"{CATALOG}.{SCHEMA}.orders_autoloader"))

al_query.awaitTermination()      # block until this batch finishes
print("rows:", spark.table(f"{CATALOG}.{SCHEMA}.orders_autoloader").count())

# COMMAND ----------

# _rescued_data captures anything that did not fit the schema — missing columns,
# TYPE MISMATCHES, and case mismatches — as JSON, with the source file path.
# Order 4 above has amount="N/A" against a DOUBLE column, so it lands here.
# Nothing is silently dropped.
display(spark.table(f"{CATALOG}.{SCHEMA}.orders_autoloader")
    .filter(col("_rescued_data").isNotNull())
    .select("order_id", "amount", "_rescued_data"))

# COMMAND ----------

# MAGIC %md ## 17 — Structured Streaming
# MAGIC → [`../02-ingestion/06-streaming-tables.md`](../02-ingestion/06-streaming-tables.md)

# COMMAND ----------

# Read a Delta table as a stream. Streaming reads require an APPEND-ONLY source;
# updates or deletes upstream break the stream unless skipChangeCommits is set.
delta_stream = (spark.readStream
    .format("delta")
    # .option("skipChangeCommits", "true")   # ignore updates/deletes upstream
    # .option("maxFilesPerTrigger", 100)     # throttle
    .table(f"{CATALOG}.{SCHEMA}.orders_autoloader"))

# COMMAND ----------

# Write a stream to a table.
# Output modes:
#   append   (default) — only NEW rows; requires an append-only query
#   complete           — the whole result table each trigger; aggregations only
#   update             — only rows that CHANGED this trigger
q = (delta_stream
    .writeStream
    .outputMode("append")
    .option("checkpointLocation", f"{BASE}/_checkpoints/passthrough")
    .trigger(availableNow=True)
    .toTable(f"{CATALOG}.{SCHEMA}.orders_stream_copy"))
q.awaitTermination()

# Trigger types:
#   .trigger(availableNow=True)              batch semantics, then stop  (serverless OK)
#   .trigger(processingTime="5 minutes")     micro-batch at an interval  (NOT on serverless)
#   .trigger(continuous="1 second")          continuous                  (NOT on serverless)
#   .trigger(once=True)                      deprecated -> use availableNow

# COMMAND ----------

# foreachBatch gives you a normal DataFrame per micro-batch — the escape hatch
# for MERGE, multiple sinks, or anything the streaming API cannot express.
def upsert_batch(batch_df, batch_id):
    print(f"batch {batch_id}: {batch_df.count()} rows")
    # batch_df.createOrReplaceTempView("updates")
    # batch_df.sparkSession.sql("MERGE INTO target USING updates ...")

# (delta_stream.writeStream
#     .foreachBatch(upsert_batch)
#     .option("checkpointLocation", f"{BASE}/_checkpoints/foreach")
#     .trigger(availableNow=True)
#     .start()).awaitTermination()

# COMMAND ----------

# Watermarks bound state for aggregations and deduplication on streams,
# so state does not grow forever.
# streamed = (delta_stream
#     .withWatermark("_ingested_at", "10 minutes")
#     .dropDuplicatesWithinWatermark(["order_id"]))

# Managing running streams.
for s in spark.streams.active:
    print(s.name, s.id, s.status)
# s.stop()

# COMMAND ----------

# MAGIC %md ## 18 — Delta operations

# COMMAND ----------

from delta.tables import DeltaTable

TBL = f"{CATALOG}.{SCHEMA}.orders_csv"
dt = DeltaTable.forName(spark, TBL)

# MERGE — the upsert. Idempotent, so safe to re-run, which matters for job retries.
updates = spark.createDataFrame(
    [(101, "C001", 999.0, "US", "2026-02-01"), (999, "C009", 10.0, "EU", "2026-02-05")],
    "order_id INT, customer STRING, amount DOUBLE, region STRING, order_date STRING")

(dt.alias("t")
   .merge(updates.alias("s"), "t.order_id = s.order_id")
   .whenMatchedUpdate(set={"amount": "s.amount"})
   .whenNotMatchedInsertAll()
   # .whenMatchedDelete(condition="s.amount < 0")
   # .whenNotMatchedBySourceDelete()          # rows in target with no source match
   .execute())

display(spark.table(TBL))

# COMMAND ----------

# Targeted update and delete.
dt.update(condition="region = 'US'", set={"region": "'USA'"})
dt.delete(condition="amount < 50")

# History — every version, who wrote it, and which operation.
display(dt.history(10))

# COMMAND ----------

# Time travel: read an earlier version of the table.
display(spark.read.format("delta").option("versionAsOf", 0).table(TBL))
# .option("timestampAsOf", "2026-08-01 00:00:00")

# Restore the table to an earlier version (writes a NEW version; nothing is lost).
# dt.restoreToVersion(0)

# COMMAND ----------

# Maintenance. On Unity Catalog MANAGED tables predictive optimization runs
# OPTIMIZE, VACUUM and ANALYZE automatically — you rarely call these by hand.
# dt.optimize().executeCompaction()                 # compact small files
# dt.optimize().executeZOrderBy("region")           # legacy; prefer liquid clustering
# dt.vacuum()                                       # default 7-day retention
# dt.vacuum(168)                                    # hours

# COMMAND ----------

# MAGIC %md ## 19 — ⚠️ Declarative pipelines — REFERENCE ONLY
# MAGIC
# MAGIC **These decorators do nothing in a normal notebook.** They only execute
# MAGIC inside a Lakeflow Spark Declarative Pipeline, where the framework owns
# MAGIC state, retries and orchestration.
# MAGIC
# MAGIC Working version: [`../../lakehouse/src/ingestion/autoloader/d_pipeline_autoloader.py`](../../lakehouse/src/ingestion/autoloader/d_pipeline_autoloader.py)
# MAGIC → [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

# COMMAND ----------

# REFERENCE ONLY — do not run.
#
# from pyspark import pipelines as dp
#
# # A streaming table: incremental, append-only. Note there is NO checkpoint
# # path — the pipeline manages stream state for you.
# @dp.table(name="bronze_orders", comment="Raw ingest")
# def bronze_orders():
#     return (spark.readStream.format("cloudFiles")
#         .option("cloudFiles.format", "json")
#         .option("cloudFiles.inferColumnTypes", "true")
#         .load(SOURCE))
#
# # EXPECTATIONS — the three actions:
# #   @dp.expect          warn  — DEFAULT. !! invalid records ARE STILL WRITTEN !!
# #   @dp.expect_or_drop  drop  — record excluded, drop count logged
# #   @dp.expect_or_fail  fail  — pipeline halts, transaction rolls back
# # Group several with expect_all / expect_all_or_drop / expect_all_or_fail.
# @dp.table(name="silver_orders")
# @dp.expect_or_fail("valid_id", "order_id IS NOT NULL")
# @dp.expect_or_drop("valid_amount", "amount >= 0")
# @dp.expect("recent", "order_date >= '2020-01-01'")          # warn only
# def silver_orders():
#     return dp.read_stream("bronze_orders").filter(col("_rescued_data").isNull())
#
# # A materialized view: results physically stored, refreshed incrementally.
# # Right for AGGREGATES, which must be recomputed rather than appended to.
# @dp.materialized_view(name="gold_daily")
# def gold_daily():
#     return spark.read.table("silver_orders").groupBy("order_date").count()

# COMMAND ----------

# MAGIC %md ## 20 — Spark config & tuning
# MAGIC → [`../03-transformation/06-tuning-parameters.md`](../03-transformation/06-tuning-parameters.md)

# COMMAND ----------

# Read a configuration value.
print("shuffle partitions:", spark.conf.get("spark.sql.shuffle.partitions"))

# Number of partitions produced by a SHUFFLE (joins, groupBy, orderBy).
# Default 200; "auto" on Databricks lets it size from the query plan.
# Too few -> spill; too many -> scheduling overhead.
spark.conf.set("spark.sql.shuffle.partitions", "auto")

# Max table size auto-broadcast in a join. Default 10 MB; -1 DISABLES broadcasting.
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", 10 * 1024 * 1024)

# Adaptive Query Execution is ON by default and handles skew automatically —
# check this before hand-rolling a salting strategy.
print("AQE:", spark.conf.get("spark.sql.adaptive.enabled"))
print("skew join:", spark.conf.get("spark.sql.adaptive.skewJoin.enabled"))

# NOTE: spark.executor.memory / spark.driver.memory CANNOT be set on serverless.
# Only six Spark properties are supported there. Change the NODE TYPE instead.

# COMMAND ----------

# MAGIC %md ## 21 — `dbutils`

# COMMAND ----------

# WIDGETS — how job task parameters reach a notebook.
# dbutils.widgets.text("name", "default", "Label")
# dbutils.widgets.dropdown("mode", "a", ["a", "b"], "Mode")
# dbutils.widgets.get("name")
# dbutils.widgets.removeAll()

# SECRETS — credentials. Read from a scope; NEVER hardcode.
# secret = dbutils.secrets.get(scope="my_scope", key="my_key")
# print(secret)   # prints "REDACTED" — secrets are auto-redacted in output,
#                 # though the variable holds the real value.
# Redaction does NOT follow a secret written into a table or file.

# FILE SYSTEM
display(dbutils.fs.ls(f"{BASE}/json"))
# dbutils.fs.mkdirs(path) / dbutils.fs.cp(src, dst) / dbutils.fs.rm(path, True)

# TASK VALUES — pass a computed value from one job task to another.
# dbutils.jobs.taskValues.set(key="row_count", value=1234)
# Downstream reference:  {{tasks.<task_name>.values.row_count}}

# NOTEBOOK CONTROL
# dbutils.notebook.run("./other_notebook", timeout_seconds=60, arguments={"x": "1"})
# dbutils.notebook.exit("done")     # returns a value to the caller

# COMMAND ----------

# MAGIC %md ## 22 — Cleanup

# COMMAND ----------

# Stop any active streams before dropping their targets.
for s in spark.streams.active:
    s.stop()

# Uncomment to remove everything this notebook created.
# spark.sql(f"DROP SCHEMA IF EXISTS {CATALOG}.{SCHEMA} CASCADE")
# NOTE: DROP on a MANAGED table deletes the data files (after the recovery
# period, default 7 days). DROP on an EXTERNAL table removes only the metadata.

print("Done. Uncomment the DROP above to clean up.")

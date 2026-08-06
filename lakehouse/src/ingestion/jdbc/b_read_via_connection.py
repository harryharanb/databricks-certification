# Databricks notebook source
# =============================================================================
# APPROACH 2 of 3 (PySpark side) — read through a Unity Catalog JDBC connection
#
# The connection created in a_uc_jdbc_connection.sql, now used from Python.
# Credentials never appear in this file -- they live in the UC connection and
# are invisible to whoever runs this notebook.
#
# WORKS ON SERVERLESS. This is the point of the whole approach.
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")
dbutils.widgets.text("connection", "pg_analytics", "UC JDBC connection name")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
CONNECTION = dbutils.widgets.get("connection")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Basic read
#
# Note what is ABSENT: no url, no user, no password. Just the connection name.
# That absence is exactly why this works on serverless.
# -----------------------------------------------------------------------------
df = (
    spark.read.format("jdbc")
    .option("databricks.connection", CONNECTION)
    .option("query", "SELECT customer_id, region, lifetime_value FROM analytics.customer_summary")
    .load()
)

df.printSchema()
display(df.limit(20))

# COMMAND ----------

# -----------------------------------------------------------------------------
# Query pushdown
#
# Filter and aggregate AT THE SOURCE so less data crosses the network. Always
# prefer this over pulling a whole table and filtering in Spark.
# -----------------------------------------------------------------------------
pushed = (
    spark.read.format("jdbc")
    .option("databricks.connection", CONNECTION)
    .option("query", """
        SELECT region,
               count(*)            AS customer_count,
               sum(lifetime_value) AS total_value
        FROM analytics.customer_summary
        WHERE created_at >= '2026-01-01'
        GROUP BY region
    """)
    .load()
)
display(pushed)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Parallel reads
#
# By default a JDBC read is SINGLE-THREADED -- one connection pulling
# everything. The parallelism trio splits it:
#
#   partitionColumn         a UNIFORMLY DISTRIBUTED, ideally INDEXED column
#   lowerBound / upperBound the range to split across
#   numPartitions           how many simultaneous queries to run
#
# Keep numPartitions <= 50. Setting it high on a large cluster "can result in
# negative performance for the remote database" -- you are pointing a lot of
# concurrent connections at a system that may not want them.
#
# These options only work if the connection's externalOptionsAllowList permits
# them, which is how the connection owner keeps control.
# -----------------------------------------------------------------------------
parallel = (
    spark.read.format("jdbc")
    .option("databricks.connection", CONNECTION)
    .option("dbtable", "analytics.customer_summary")
    .option("partitionColumn", "customer_id")
    .option("lowerBound", "1")
    .option("upperBound", "1000000")
    .option("numPartitions", "8")          # keep <= 50
    .option("fetchSize", "1000")           # too low -> round trips
                                           # too high -> driver OOM
    .load()
)
print(f"partitions: {parallel.rdd.getNumPartitions()}")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Land it in bronze
# -----------------------------------------------------------------------------
from pyspark.sql.functions import current_timestamp

TARGET = f"{CATALOG}.{SCHEMA}.customer_summary_jdbc"

(df.withColumn("_ingested_at", current_timestamp())
   .write.mode("overwrite")
   .saveAsTable(TARGET))

print(f"wrote {spark.table(TARGET).count()} rows to {TARGET}")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Writing BACK to the source
#
# Supported through the Spark Data Source API only, and only as APPEND or
# OVERWRITE OF WHOLE TABLES -- there is no row-level DML. remote_query() in SQL
# cannot write at all.
# -----------------------------------------------------------------------------
# (df.write.format("jdbc")
#    .option("databricks.connection", CONNECTION)
#    .option("dbtable", "analytics.customer_summary_copy")
#    .mode("overwrite")          # or "append"
#    .save())

# COMMAND ----------

# -----------------------------------------------------------------------------
# Scheduling
#
# The exam objective ends "...usually orchestrated and scheduled with Lakeflow
# Jobs." This notebook is wired into resources/job-ingestion.yml as a task, so
# it runs on a schedule alongside the file-based ingestion.
# -----------------------------------------------------------------------------

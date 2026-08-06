# Databricks notebook source
# =============================================================================
# APPROACH 3 of 3 — raw JDBC with inline credentials
#
# !! CLASSIC COMPUTE ONLY — THIS WILL NOT WORK ON SERVERLESS !!
#
# The traditional pattern, included for completeness and because plenty of
# existing code looks like this. On serverless it fails: "you must use Unity
# Catalog to connect to external data sources", which rules out passing
# url/user/password inline as Spark options.
#
# Prefer, in order:
#   1. a bundled connector          c_bundled_connector.py
#   2. a UC JDBC connection         a_uc_jdbc_connection.sql
#   3. this                         only on classic compute, only when 1 and 2
#                                   genuinely do not fit
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Fail fast with a useful message rather than a confusing Spark error
# -----------------------------------------------------------------------------
def looks_serverless() -> bool:
    try:
        # Serverless does not expose these classic-compute settings.
        return spark.conf.get("spark.databricks.clusterUsageTags.clusterId", None) is None
    except Exception:
        return True


if looks_serverless():
    print("=" * 68)
    print("  This notebook appears to be running on SERVERLESS compute.")
    print("=" * 68)
    print("""
  Raw JDBC with inline url/user/password is NOT supported on serverless.

  What IS supported on serverless:
    * bundled connectors      -> c_bundled_connector.py
    * UC JDBC connections     -> a_uc_jdbc_connection.sql
                                 b_read_via_connection.py

  To run THIS notebook, attach it to CLASSIC compute.

  Note the limitation is about GOVERNANCE, not capability: serverless can
  absolutely reach external databases -- it just requires the credentials and
  driver to be Unity Catalog governed.
""")

# COMMAND ----------

# -----------------------------------------------------------------------------
# The raw pattern
#
# Credentials still come from a secret scope. Databricks recommends storing
# them in secrets rather than embedding them in the JDBC URL -- and a UC
# connection is better still, because it removes credential handling from user
# code entirely.
# -----------------------------------------------------------------------------
JDBC_URL = "jdbc:postgresql://analytics.internal.example.com:5432/reporting"
USER = dbutils.secrets.get("lakehouse_scope", "pg_user")
PASSWORD = dbutils.secrets.get("lakehouse_scope", "pg_password")

df = (
    spark.read
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", "analytics.customer_summary")
    .option("user", USER)
    .option("password", PASSWORD)
    .load()
)

display(df.limit(20))

# COMMAND ----------

# -----------------------------------------------------------------------------
# Query pushdown — a subquery in dbtable
#
# The source database does the filtering, so less data crosses the wire.
# -----------------------------------------------------------------------------
pushed = (
    spark.read
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", """
        (SELECT region, count(*) AS n, sum(lifetime_value) AS total
         FROM analytics.customer_summary
         WHERE created_at >= '2026-01-01'
         GROUP BY region) AS t
    """)
    .option("user", USER)
    .option("password", PASSWORD)
    .load()
)
display(pushed)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Parallelism and fetch size
#
#   numPartitions <= 50, on an INDEXED partitionColumn
#   fetchSize: too low -> excessive round trips; too high -> memory errors
#     (Oracle's default fetchSize is 10; raising it to 100 cuts the number of
#      queries by a factor of 10)
# -----------------------------------------------------------------------------
parallel = (
    spark.read
    .format("jdbc")
    .option("url", JDBC_URL)
    .option("dbtable", "analytics.customer_summary")
    .option("user", USER)
    .option("password", PASSWORD)
    .option("partitionColumn", "customer_id")
    .option("lowerBound", "1")
    .option("upperBound", "1000000")
    .option("numPartitions", "8")
    .option("fetchSize", "1000")
    .load()
)
print(f"partitions: {parallel.rdd.getNumPartitions()}")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Writes — create (default) / append / overwrite
# -----------------------------------------------------------------------------
# (df.write.format("jdbc")
#    .option("url", JDBC_URL)
#    .option("dbtable", "analytics.customer_summary_copy")
#    .option("user", USER).option("password", PASSWORD)
#    .mode("append")
#    .save())

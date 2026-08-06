# Databricks notebook source
# =============================================================================
# APPROACH 1 of 3 — bundled connectors
#
# Databricks Runtime ships optimized connectors for the common sources. No
# driver JAR to upload, no UC connection to create, and they WORK ON SERVERLESS.
#
#   PostgreSQL · SQL Server · MySQL/MariaDB · Snowflake
#   Amazon Redshift · Google BigQuery · Azure Synapse · HTTP
#
# These are exactly the source names in the serverless "supported read data
# sources" list (MYSQL, POSTGRESQL, SQLSERVER, REDSHIFT, SNOWFLAKE, SQLDW,
# BIGQUERY, ...). That list is not decoration -- it is what makes reading an
# external database from serverless possible at all.
#
# WRITES on serverless are supported for:
#   PostgreSQL · SQL Server · MySQL · Snowflake · Redshift
#
# Try this FIRST. Only fall back to a UC JDBC connection (approach 2) when your
# source has no bundled connector.
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")

# Credentials always from a secret scope -- never inline, never in Git.
PG_HOST = "analytics.internal.example.com"
PG_USER = dbutils.secrets.get("lakehouse_scope", "pg_user")
PG_PASSWORD = dbutils.secrets.get("lakehouse_scope", "pg_password")

# COMMAND ----------

# -----------------------------------------------------------------------------
# PostgreSQL
#
# Spark options for bundled data sources are RESTRICTED to `query`, `dbtable`,
# and connector-specific options -- you cannot pass arbitrary JDBC properties
# the way you can on classic compute with a raw JDBC read.
# -----------------------------------------------------------------------------
pg_df = (
    spark.read.format("postgresql")
    .option("host", PG_HOST)
    .option("port", "5432")
    .option("database", "reporting")
    .option("user", PG_USER)
    .option("password", PG_PASSWORD)
    .option("query", """
        SELECT customer_id, region, lifetime_value, created_at
        FROM analytics.customer_summary
        WHERE created_at >= '2026-01-01'
    """)
    .load()
)

pg_df.printSchema()
display(pg_df.limit(20))

# COMMAND ----------

# -----------------------------------------------------------------------------
# Snowflake — same shape, different connector name
# -----------------------------------------------------------------------------
# sf_df = (
#     spark.read.format("snowflake")
#     .option("host", "myorg.snowflakecomputing.com")
#     .option("user", dbutils.secrets.get("lakehouse_scope", "sf_user"))
#     .option("password", dbutils.secrets.get("lakehouse_scope", "sf_password"))
#     .option("database", "ANALYTICS")
#     .option("schema", "PUBLIC")
#     .option("warehouse", "COMPUTE_WH")
#     .option("dbtable", "CUSTOMER_SUMMARY")
#     .load()
# )

# COMMAND ----------

# -----------------------------------------------------------------------------
# Land it in bronze
# -----------------------------------------------------------------------------
from pyspark.sql.functions import current_timestamp

TARGET = f"{CATALOG}.{SCHEMA}.customer_summary_bundled"

(pg_df.withColumn("_ingested_at", current_timestamp())
      .write.mode("overwrite")
      .saveAsTable(TARGET))

print(f"wrote {spark.table(TARGET).count()} rows to {TARGET}")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Write back — supported on serverless for PostgreSQL, SQL Server, MySQL,
# Snowflake and Redshift.
# -----------------------------------------------------------------------------
# (pg_df.write.format("postgresql")
#       .option("host", PG_HOST)
#       .option("port", "5432")
#       .option("database", "reporting")
#       .option("user", PG_USER)
#       .option("password", PG_PASSWORD)
#       .option("dbtable", "analytics.customer_summary_copy")
#       .mode("overwrite")
#       .save())

# COMMAND ----------

# -----------------------------------------------------------------------------
# One more serverless constraint worth knowing
#
# Custom third-party Spark JARs can ONLY be installed on dedicated clusters.
# On serverless or standard clusters you must use a bundled connector (this
# file) or a UC JDBC connection (a_uc_jdbc_connection.sql). There is no third
# way to get a driver onto serverless.
# -----------------------------------------------------------------------------

# Databricks notebook source
# =============================================================================
# SURFACE D — Auto Loader inside a Lakeflow Spark Declarative Pipeline
#              (formerly Delta Live Tables / DLT)
#
# Same engine again, now at the MOST MANAGED altitude. Databricks recommends
# running Auto Loader inside pipelines for production, because you get:
#   * autoscaling compute (cost savings)
#   * data quality checks via expectations
#   * orchestration, monitoring and retries handled for you
#
# This file is the pipeline SOURCE. It is not run directly -- it is referenced
# by resources/pipeline-autoloader.yml and executed by the pipeline.
#
# Produces: bronze_orders -> silver_orders (a first taste of Domain 3)
# =============================================================================

from pyspark import pipelines as dp
from pyspark.sql.functions import col, current_timestamp, upper, trim

# Pipeline configuration comes from the `configuration` block in the bundle
# resource YAML, which is how dev/test/prod supply different catalogs.
CATALOG = spark.conf.get("lab.catalog", "lakehouse_dev")
SCHEMA = spark.conf.get("lab.bronze_schema", "bronze")
VOLUME = spark.conf.get("lab.landing_volume", "landing")

SOURCE = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/orders_json"


# -----------------------------------------------------------------------------
# BRONZE — raw ingest, no validation
#
# Bronze keeps data in its original fidelity and acts as the single source of
# truth, so it is deliberately NOT validated here. Note there is no explicit
# checkpoint path: the pipeline manages stream state for you. That is one of
# the concrete benefits of moving up an altitude.
# -----------------------------------------------------------------------------
@dp.table(
    name="bronze_orders",
    comment="Raw orders ingested from the landing volume via Auto Loader.",
    table_properties={"quality": "bronze"},
)
def bronze_orders():
    return (
        spark.readStream
        .format("cloudFiles")
        .option("cloudFiles.format", "json")
        .option("cloudFiles.inferColumnTypes", "true")
        # No cloudFiles.schemaLocation needed -- the pipeline handles it.
        .load(SOURCE)
        .withColumn("_source_file", col("_metadata.file_path"))
        .withColumn("_ingested_at", current_timestamp())
    )


# -----------------------------------------------------------------------------
# QUARANTINE — the rescued records, kept rather than discarded
#
# Splitting rescued rows into their own table is the practical way to act on
# _rescued_data: bronze stays complete, and someone can actually go and fix
# the source system.
# -----------------------------------------------------------------------------
@dp.table(
    name="bronze_orders_quarantine",
    comment="Records whose values did not match the inferred schema.",
)
def bronze_orders_quarantine():
    return (
        dp.read_stream("bronze_orders")
        .filter(col("_rescued_data").isNotNull())
    )


# -----------------------------------------------------------------------------
# SILVER — cleaned and validated
#
# The three expectation actions, used together on purpose:
#
#   @dp.expect          warn — !! invalid records ARE STILL WRITTEN !!
#   @dp.expect_or_drop  drop — record excluded, drop count logged
#   @dp.expect_or_fail  fail — pipeline halts, transaction rolls back
#
# Silver's job (Domain 3): schema enforcement, deduplication, normalization,
# and handling nulls and late-arriving data.
# -----------------------------------------------------------------------------
@dp.table(
    name="silver_orders",
    comment="Cleaned orders: typed, normalized, deduplicated, quality-gated.",
    table_properties={"quality": "silver"},
)
@dp.expect_or_fail("valid_order_id", "order_id IS NOT NULL")
@dp.expect_or_drop("valid_amount", "amount >= 0")
@dp.expect_or_drop("known_region", "region IN ('US', 'EU', 'APAC')")
@dp.expect("recent_order", "order_date >= '2020-01-01'")          # warn only
def silver_orders():
    return (
        dp.read_stream("bronze_orders")
        # Drop rows that failed schema matching -- they live in quarantine.
        .filter(col("_rescued_data").isNull())
        # 1. standardize types
        .withColumn("order_id", col("order_id").cast("bigint"))
        .withColumn("order_date", col("order_date").cast("date"))
        .withColumn("amount", col("amount").cast("decimal(12,2)"))
        # 2. normalize text
        .withColumn("region", upper(trim(col("region"))))
        # 3. drop ingestion-only columns
        .drop("_rescued_data")
    )


# -----------------------------------------------------------------------------
# GOLD — an aggregate, as a MATERIALIZED VIEW rather than a streaming table
#
# The distinction matters:
#   streaming table   incremental, APPEND-ONLY -- right for ingest
#   materialized view results physically stored, refreshed incrementally --
#                     right for AGGREGATES, because an aggregate must be
#                     recomputed, not appended to
# -----------------------------------------------------------------------------
@dp.materialized_view(
    name="gold_daily_revenue",
    comment="Daily revenue by region for BI. Refreshed incrementally.",
    table_properties={"quality": "gold"},
)
def gold_daily_revenue():
    return (
        spark.read.table("silver_orders")
        .groupBy("order_date", "region")
        .agg(
            {"amount": "sum", "order_id": "count"}
        )
        .withColumnRenamed("sum(amount)", "total_revenue")
        .withColumnRenamed("count(order_id)", "order_count")
    )

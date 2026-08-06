# Databricks notebook source
# =============================================================================
# SURFACE A — Auto Loader via the `cloudFiles` Structured Streaming source
#
# This is THE ENGINE. Everything else in this folder (read_files, streaming
# tables, pipelines) is a higher-level surface over exactly this.
#
# Auto Loader "incrementally and efficiently processes new data files as they
# arrive in cloud storage without any additional setup."
#
# Target table: {catalog}.{bronze}.orders_cloudfiles
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")
dbutils.widgets.text("volume", "landing", "Landing volume")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
VOLUME = dbutils.widgets.get("volume")

SOURCE = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/orders_json"
TABLE = f"{CATALOG}.{SCHEMA}.orders_cloudfiles"

# Checkpoint + inferred schema live in a SEPARATE volume from the data.
# Never place these where a cloud lifecycle policy can delete them: losing the
# checkpoint corrupts stream state and forces a full reprocess from scratch.
CHECKPOINT = f"/Volumes/{CATALOG}/{SCHEMA}/checkpoints/orders_cloudfiles/_checkpoint"
SCHEMA_LOC = f"/Volumes/{CATALOG}/{SCHEMA}/checkpoints/orders_cloudfiles/_schema"

print(f"source     : {SOURCE}")
print(f"table      : {TABLE}")
print(f"checkpoint : {CHECKPOINT}")

# COMMAND ----------

# Row count BEFORE this run, so we can prove exactly-once processing.
try:
    before = spark.table(TABLE).count()
except Exception:
    before = 0
print(f"rows before this run: {before}")

# COMMAND ----------

# -----------------------------------------------------------------------------
# The three options every Auto Loader stream needs
#
#   1. cloudFiles.format          what the source files are
#   2. cloudFiles.schemaLocation  where the inferred schema lives  (read side)
#   3. checkpointLocation         where ingestion state lives      (write side)
#
# schemaLocation is the switch that enables BOTH schema inference and schema
# evolution. Without it you get neither.
# -----------------------------------------------------------------------------
stream = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)

    # DEFAULT IS false. Untyped formats (JSON, CSV, XML) otherwise infer every
    # column as STRING. We set true so wave 2's bad `amount` values become a
    # genuine TYPE MISMATCH and land in _rescued_data -- which is the point.
    .option("cloudFiles.inferColumnTypes", "true")

    # Default mode is addNewColumns (when no schema is supplied). Stated
    # explicitly here because its behaviour surprises people: on a new column
    # it updates the schema location, FAILS the stream with
    # UnknownFieldException, and expects a restart. See e_schema_evolution_demo.
    .option("cloudFiles.schemaEvolutionMode", "addNewColumns")

    # ---- File discovery -----------------------------------------------------
    # Directory listing is the default and needs only storage read access, so
    # it is what this lab uses.
    #
    # For production at scale, Databricks recommends FILE NOTIFICATION mode
    # instead: directory listing continuously lists the whole directory and can
    # significantly increase LIST API costs. File notification subscribes to
    # cloud events (on AWS: SNS for notification + SQS for the queue, limit 100
    # per bucket) and handles millions of files per hour. It needs broader IAM
    # permissions, which is why it is commented out here.
    #
    # .option("cloudFiles.useNotifications", "true")
    #
    # Neither mode guarantees the ORDER in which files are discovered.

    .load(SOURCE)
)

# _metadata is a hidden column on every file source. Selecting file_path makes
# it obvious which physical file each row came from.
from pyspark.sql.functions import col, current_timestamp

stream = (
    stream
    .withColumn("_source_file", col("_metadata.file_path"))
    .withColumn("_ingested_at", current_timestamp())
)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Trigger.AvailableNow — "batch mode"
#
# Processes every file that arrived before the query started, as a batch job,
# then STOPS. This is what the exam objective means by using Auto Loader "in
# batch modes", and it is the right trigger for scheduled ingestion.
#
# On serverless compute this is effectively your only option:
#   AvailableNow  supported
#   Once          supported but deprecated
#   ProcessingTime  NOT supported
#   Continuous      NOT supported
# -----------------------------------------------------------------------------
query = (
    stream.writeStream
    .option("checkpointLocation", CHECKPOINT)
    .option("mergeSchema", "true")
    .trigger(availableNow=True)
    .toTable(TABLE)
)

query.awaitTermination()
print("stream finished")

# COMMAND ----------

# -----------------------------------------------------------------------------
# ASSERTIONS — make the behaviour observable instead of assumed
# -----------------------------------------------------------------------------
after = spark.table(TABLE).count()
new_rows = after - before

print("=" * 62)
print(f"  rows before : {before}")
print(f"  rows after  : {after}")
print(f"  new rows    : {new_rows}")
print("=" * 62)

if before > 0 and new_rows == 0:
    print("\n  EXACTLY-ONCE CONFIRMED")
    print("  No new files, so no new rows. Auto Loader tracks files BY PATH")
    print("  in a RocksDB store inside the checkpoint. Re-running is a no-op.")
elif before > 0:
    print(f"\n  {new_rows} new rows -- a new wave landed since the last run.")

# COMMAND ----------

# -----------------------------------------------------------------------------
# The rescued data column
#
# _rescued_data captures anything that did not fit the schema -- missing
# columns, TYPE MISMATCHES, and case mismatches -- as JSON, along with the
# source file path. Nothing is silently dropped.
#
# After wave 2 you should see exactly 2 rows here (orders 1013 and 1017).
# -----------------------------------------------------------------------------
rescued = spark.table(TABLE).filter(col("_rescued_data").isNotNull())
n_rescued = rescued.count()

print(f"\n  rescued rows: {n_rescued}")
if n_rescued:
    print("  These records were preserved rather than dropped:\n")
    rescued.select("order_id", "amount", "_rescued_data").show(truncate=False)
else:
    print("  None yet -- run wave 2 of the generator to create some.")

# COMMAND ----------

display(spark.table(TABLE).orderBy("order_id"))

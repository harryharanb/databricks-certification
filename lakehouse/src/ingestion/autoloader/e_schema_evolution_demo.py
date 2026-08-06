# Databricks notebook source
# =============================================================================
# SCHEMA EVOLUTION DEMO — watch the default mode fail on purpose
#
# The single most counter-intuitive Auto Loader behaviour, made observable.
#
# Under the default mode (addNewColumns, used when no schema is supplied), a
# new column does NOT quietly appear. Auto Loader:
#
#     new column arrives
#            |
#     schema updated in the schema location
#            |
#     STREAM FAILS with UnknownFieldException     <-- by design
#            |
#     you restart
#            |
#     stream resumes with the evolved schema      <-- data intact
#
# The failure IS the mechanism by which the evolved schema is handed to you.
# In production a job RETRY POLICY makes the restart automatic -- which is why
# this Domain 2 behaviour is really answered by Domain 4 (retries).
#
# HOW TO RUN
#   1. generator wave=reset, then wave=1  -> run this notebook  (succeeds)
#   2. generator wave=2                   -> run this notebook  (succeeds,
#                                            2 rows land in _rescued_data)
#   3. generator wave=3                   -> run this notebook  (FAILS)
#      run this notebook AGAIN            -> succeeds, promo_code present
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")
dbutils.widgets.text("volume", "landing", "Landing volume")
dbutils.widgets.dropdown("evolution_mode", "addNewColumns",
                         ["addNewColumns", "addNewColumnsWithTypeWidening",
                          "rescue", "failOnNewColumns", "none"],
                         "Schema evolution mode")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
VOLUME = dbutils.widgets.get("volume")
MODE = dbutils.widgets.get("evolution_mode")

SOURCE = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}/orders_json"
TABLE = f"{CATALOG}.{SCHEMA}.orders_evolution_demo"
CHECKPOINT = f"/Volumes/{CATALOG}/{SCHEMA}/checkpoints/evolution_demo/_checkpoint"
SCHEMA_LOC = f"/Volumes/{CATALOG}/{SCHEMA}/checkpoints/evolution_demo/_schema"

# COMMAND ----------

# -----------------------------------------------------------------------------
# What each mode does
# -----------------------------------------------------------------------------
MODES = {
    "addNewColumns": (
        "DEFAULT when no schema is supplied. Adds the new column to the schema "
        "location, then FAILS the stream with UnknownFieldException. Restart to "
        "resume with the evolved schema."),
    "addNewColumnsWithTypeWidening": (
        "As above, and additionally WIDENS compatible types (int -> long) "
        "instead of failing on them."),
    "rescue": (
        "NEVER evolves the schema. Every new column goes into _rescued_data. "
        "The stream keeps running."),
    "failOnNewColumns": (
        "Fails PERMANENTLY. Requires you to update the schema or remove the "
        "offending data -- a restart alone will not help."),
    "none": (
        "DEFAULT when a schema IS supplied. New columns are ignored entirely; "
        "no schema updates happen."),
}

print(f"mode selected : {MODE}")
print(f"behaviour     : {MODES[MODE]}")
print(f"\ntable         : {TABLE}")
print(f"schema loc    : {SCHEMA_LOC}")

# COMMAND ----------

# Current state before this run
try:
    before_df = spark.table(TABLE)
    before = before_df.count()
    cols_before = set(before_df.columns)
except Exception:
    before, cols_before = 0, set()

print(f"rows before   : {before}")
print(f"columns before: {sorted(cols_before) or 'table does not exist yet'}")

# COMMAND ----------

from pyspark.sql.functions import col

stream = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)
    .option("cloudFiles.inferColumnTypes", "true")
    .option("cloudFiles.schemaEvolutionMode", MODE)
    .load(SOURCE)
)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Run it. Wave 3 is where addNewColumns bites.
# -----------------------------------------------------------------------------
failed_with_unknown_field = False

try:
    query = (
        stream.writeStream
        .option("checkpointLocation", CHECKPOINT)
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable(TABLE)
    )
    query.awaitTermination()
    print("stream completed without error")

except Exception as e:
    msg = str(e)
    if "UnknownFieldException" in msg or "NEW_FIELDS" in msg.upper():
        failed_with_unknown_field = True
        print("=" * 66)
        print("  STREAM FAILED — UnknownFieldException")
        print("=" * 66)
        print("""
  This is EXPECTED and CORRECT under addNewColumns.

  What just happened:
    * a new column (promo_code) appeared in the source
    * Auto Loader wrote the evolved schema to the schema location
    * the stream then failed deliberately, to hand you that schema

  What to do:
    * RE-RUN this notebook. It will pick up the evolved schema and continue.
    * In production, a job retry policy does this automatically -- which is
      exactly why Auto Loader schema evolution and Lakeflow Jobs retries are
      taught together.

  No data was lost. Nothing needs repairing.
""")
    else:
        raise

# COMMAND ----------

# -----------------------------------------------------------------------------
# Result
# -----------------------------------------------------------------------------
try:
    after_df = spark.table(TABLE)
    after = after_df.count()
    cols_after = set(after_df.columns)
except Exception:
    after, cols_after = 0, set()

new_cols = cols_after - cols_before

print("=" * 66)
print(f"  rows   : {before} -> {after}   (+{after - before})")
print(f"  columns: {len(cols_before)} -> {len(cols_after)}")
if new_cols:
    print(f"  NEW COLUMNS PICKED UP: {sorted(new_cols)}")
if failed_with_unknown_field:
    print("\n  Stream failed as designed. RE-RUN this notebook to continue.")
print("=" * 66)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Rescued data — the enforcement half of "schema enforcement and evolution"
#
# Records that did not fit are preserved here as JSON, with their source file
# path, rather than being dropped.
# -----------------------------------------------------------------------------
if after and "_rescued_data" in cols_after:
    rescued = spark.table(TABLE).filter(col("_rescued_data").isNotNull())
    print(f"rescued rows: {rescued.count()}")
    if rescued.count():
        rescued.select("order_id", "amount", "_rescued_data").show(truncate=False)

# COMMAND ----------

# -----------------------------------------------------------------------------
# Inspect the schema location itself
#
# The inferred schema and its history live in a _schemas directory here.
# Auto Loader samples the first 50 GB or 1000 files (whichever comes first)
# when it first infers.
# -----------------------------------------------------------------------------
try:
    display(dbutils.fs.ls(SCHEMA_LOC))
except Exception as e:
    print(f"(schema location not readable yet: {e})")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Reset just this demo (leaves the other surfaces alone)
# -----------------------------------------------------------------------------
# spark.sql(f"DROP TABLE IF EXISTS {TABLE}")
# dbutils.fs.rm(CHECKPOINT, True)
# dbutils.fs.rm(SCHEMA_LOC, True)

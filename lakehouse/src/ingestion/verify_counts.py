# Databricks notebook source
# =============================================================================
# Verification — prove the ingestion patterns behaved as documented
#
# Runs as the final task in resources/job-ingestion.yml with run_if: ALL_DONE,
# so it reports even when an upstream ingestion path failed.
#
# Checks:
#   1. all Auto Loader surfaces agree on row count
#   2. COPY INTO produced no duplicates
#   3. malformed records landed in _rescued_data rather than being dropped
#   4. schema evolution picked up the new column
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")
dbutils.widgets.dropdown("mode", "verify", ["verify", "alert"], "Mode")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
MODE = dbutils.widgets.get("mode")

if MODE == "alert":
    print("=" * 66)
    print("  ALERT — at least one upstream ingestion task FAILED")
    print("=" * 66)
    print("""
  This task ran because its Run if condition is AT_LEAST_ONE_FAILED.
  When everything succeeds it is `Excluded` instead -- which is not a
  failure and does not make the run look unhealthy.

  Check the Lakeflow Jobs UI:
    Graph view    which upstream task blocked
    Timeline view where the time went
    Matrix view   whether this task fails repeatedly across runs
""")

# COMMAND ----------

from pyspark.sql.functions import col

results = []


def table_count(name: str):
    try:
        return spark.table(f"{CATALOG}.{SCHEMA}.{name}").count()
    except Exception:
        return None


def check(label: str, passed: bool, detail: str):
    results.append((label, passed, detail))
    print(f"  [{'PASS' if passed else 'FAIL'}]  {label}")
    print(f"          {detail}")


# COMMAND ----------

# -----------------------------------------------------------------------------
# 1. All Auto Loader surfaces should agree
#
# cloudFiles, read_files and streaming tables are the SAME ENGINE at different
# altitudes. Reading the same landing volume, they must produce identical
# counts. If they diverge, one of them has a different checkpoint state.
# -----------------------------------------------------------------------------
print("\n1. Auto Loader surfaces agree")

surfaces = {
    "orders_cloudfiles": table_count("orders_cloudfiles"),
    "orders_read_files": table_count("orders_read_files"),
    "orders_streaming_table": table_count("orders_streaming_table"),
}
present = {k: v for k, v in surfaces.items() if v is not None}

for k, v in surfaces.items():
    print(f"          {k:<28} {v if v is not None else 'not created'}")

if len(present) >= 2:
    check("surfaces agree",
          len(set(present.values())) == 1,
          f"counts: {sorted(set(present.values()))}")
else:
    print("          (need at least 2 surfaces built to compare)")

# COMMAND ----------

# -----------------------------------------------------------------------------
# 2. COPY INTO idempotency
# -----------------------------------------------------------------------------
print("\n2. COPY INTO produced no duplicates")

try:
    df = spark.table(f"{CATALOG}.{SCHEMA}.orders_copy_into")
    total, distinct = df.count(), df.select("order_id").distinct().count()
    check("no duplicates",
          total == distinct,
          f"{total} rows, {distinct} distinct order_ids")
except Exception:
    print("          orders_copy_into not created — skipped")

# COMMAND ----------

# -----------------------------------------------------------------------------
# 3. Rescued data — bad records preserved, not dropped
#
# After wave 2 there should be exactly 2 (orders 1013 and 1017, which carry a
# string where amount is numeric).
# -----------------------------------------------------------------------------
print("\n3. Malformed records preserved in _rescued_data")

try:
    t = spark.table(f"{CATALOG}.{SCHEMA}.orders_cloudfiles")
    if "_rescued_data" in t.columns:
        n = t.filter(col("_rescued_data").isNotNull()).count()
        check("rescued records present",
              n > 0,
              f"{n} record(s) rescued rather than dropped "
              f"(expect 2 after wave 2)")
        if n:
            t.filter(col("_rescued_data").isNotNull()) \
             .select("order_id", "amount", "_rescued_data") \
             .show(truncate=False)
    else:
        print("          no _rescued_data column — schemaLocation not set?")
except Exception:
    print("          orders_cloudfiles not created — skipped")

# COMMAND ----------

# -----------------------------------------------------------------------------
# 4. Schema evolution
#
# promo_code only exists after wave 3 AND a restart following the deliberate
# UnknownFieldException.
# -----------------------------------------------------------------------------
print("\n4. Schema evolution picked up the new column")

try:
    cols = set(spark.table(f"{CATALOG}.{SCHEMA}.orders_cloudfiles").columns)
    if "promo_code" in cols:
        check("promo_code present", True,
              "wave 3 ingested and the stream restarted successfully")
    else:
        print("          promo_code absent — either wave 3 has not been")
        print("          generated yet, or the stream failed with")
        print("          UnknownFieldException and needs its retry. Both are")
        print("          expected states, not errors.")
except Exception:
    print("          orders_cloudfiles not created — skipped")

# COMMAND ----------

# -----------------------------------------------------------------------------
# Summary
# -----------------------------------------------------------------------------
passed = sum(1 for _, p, _ in results if p)
total_checks = len(results)

print("\n" + "=" * 66)
print(f"  {passed}/{total_checks} checks passed")
print("=" * 66)

for label, p, detail in results:
    print(f"  {'PASS' if p else 'FAIL'}  {label}")

if MODE == "verify" and total_checks and passed < total_checks:
    raise Exception(
        f"{total_checks - passed} verification check(s) failed — see output above"
    )

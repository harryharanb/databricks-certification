# Databricks notebook source
# =============================================================================
# Sample data generator — the engine behind every ingestion demo in this repo
#
# Writes JSON (and CSV) order files into the landing volume in three WAVES.
# The waves are not arbitrary: each one is designed to trigger a specific
# Auto Loader behaviour that is otherwise hard to observe.
#
#   WAVE 1  10 clean records          -> baseline ingest
#   WAVE 2  10 records, 2 malformed   -> populates the _rescued_data column
#   WAVE 3   5 records, NEW COLUMN    -> triggers schema evolution:
#                                        UnknownFieldException, then a restart
#                                        resumes with the evolved schema
#
# Cumulative row count after all three waves: 25
#
# Data is deterministic (no randomness) so the assertions in the ingestion
# scripts are exact and repeatable.
#
# Runs on serverless. Plain Python file IO against /Volumes works because
# Unity Catalog volumes are POSIX-accessible.
# =============================================================================

# COMMAND ----------

dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
dbutils.widgets.text("schema", "bronze", "Schema")
dbutils.widgets.text("volume", "landing", "Landing volume")
dbutils.widgets.dropdown("wave", "1", ["1", "2", "3", "all", "reset"], "Wave")

CATALOG = dbutils.widgets.get("catalog")
SCHEMA = dbutils.widgets.get("schema")
VOLUME = dbutils.widgets.get("volume")
WAVE = dbutils.widgets.get("wave")

BASE = f"/Volumes/{CATALOG}/{SCHEMA}/{VOLUME}"
ORDERS_JSON = f"{BASE}/orders_json"
ORDERS_CSV = f"{BASE}/orders_csv"

print(f"Landing base : {BASE}")
print(f"Wave         : {WAVE}")

# COMMAND ----------

import json
import os
import shutil

os.makedirs(ORDERS_JSON, exist_ok=True)
os.makedirs(ORDERS_CSV, exist_ok=True)


def write_json_file(path: str, records: list) -> None:
    """One JSON object per line (JSON Lines) — the format Auto Loader expects
    by default. Multi-line JSON needs `multiLine`, demonstrated in COPY INTO."""
    with open(path, "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    print(f"  wrote {len(records):>2} records -> {os.path.basename(path)}")


def order(oid, cust, date, amount, region, **extra):
    rec = {
        "order_id": oid,
        "customer_id": cust,
        "order_date": date,
        "amount": amount,
        "region": region,
    }
    rec.update(extra)
    return rec


# COMMAND ----------

# -----------------------------------------------------------------------------
# WAVE 1 — clean baseline (10 records across 2 files)
#
# Two files rather than one so you can see Auto Loader tracking files
# individually. Re-running the ingest after this wave must NOT change the row
# count: files are tracked by path and processed exactly once.
# -----------------------------------------------------------------------------
def wave_1():
    print("WAVE 1 — clean baseline")
    write_json_file(f"{ORDERS_JSON}/wave1_a.json", [
        order(1001, "C001", "2026-01-05", 250.00, "US"),
        order(1002, "C002", "2026-01-05", 125.50, "EU"),
        order(1003, "C003", "2026-01-06", 940.25, "US"),
        order(1004, "C001", "2026-01-06", 15.99, "APAC"),
        order(1005, "C004", "2026-01-07", 3200.00, "US"),
    ])
    write_json_file(f"{ORDERS_JSON}/wave1_b.json", [
        order(1006, "C005", "2026-01-07", 78.40, "EU"),
        order(1007, "C002", "2026-01-08", 460.00, "EU"),
        order(1008, "C006", "2026-01-08", 12.00, "APAC"),
        order(1009, "C003", "2026-01-09", 1875.75, "US"),
        order(1010, "C007", "2026-01-09", 55.10, "APAC"),
    ])


# COMMAND ----------

# -----------------------------------------------------------------------------
# WAVE 2 — malformed records (10 records, 2 of them bad)
#
# Orders 1013 and 1017 carry a STRING where `amount` is otherwise numeric.
# With cloudFiles.inferColumnTypes=true this is a type mismatch, and Auto
# Loader routes the offending values into the _rescued_data column rather than
# dropping the row. That is the whole point: bad data is never silently lost.
#
# _rescued_data captures three things — missing columns, type mismatches and
# case mismatches — as JSON, together with the source file path.
# -----------------------------------------------------------------------------
def wave_2():
    print("WAVE 2 — 2 malformed records (type mismatch on `amount`)")
    write_json_file(f"{ORDERS_JSON}/wave2_a.json", [
        order(1011, "C008", "2026-01-10", 300.00, "US"),
        order(1012, "C009", "2026-01-10", 89.99, "EU"),
        order(1013, "C010", "2026-01-11", "NOT_A_NUMBER", "US"),   # <-- bad
        order(1014, "C011", "2026-01-11", 640.00, "APAC"),
        order(1015, "C012", "2026-01-12", 2100.00, "US"),
    ])
    write_json_file(f"{ORDERS_JSON}/wave2_b.json", [
        order(1016, "C013", "2026-01-12", 45.00, "EU"),
        order(1017, "C014", "2026-01-13", "PENDING", "EU"),        # <-- bad
        order(1018, "C015", "2026-01-13", 999.00, "APAC"),
        order(1019, "C016", "2026-01-14", 74.25, "US"),
        order(1020, "C017", "2026-01-14", 1500.00, "US"),
    ])


# COMMAND ----------

# -----------------------------------------------------------------------------
# WAVE 3 — schema evolution (5 records with a NEW column)
#
# Every record gains `promo_code`, which the stream has never seen.
#
# Under the DEFAULT evolution mode (addNewColumns, used when no schema is
# supplied) this does NOT silently succeed. Auto Loader:
#   1. adds the new column to the schema location,
#   2. FAILS the stream with UnknownFieldException,
#   3. and expects you to restart, at which point it resumes with the
#      evolved schema.
#
# The failure is by design — it is how the evolved schema is handed to you.
# In production a job retry policy makes the restart automatic, which is why
# this ties directly to Domain 4 (retries).
# -----------------------------------------------------------------------------
def wave_3():
    print("WAVE 3 — new column `promo_code` (triggers schema evolution)")
    write_json_file(f"{ORDERS_JSON}/wave3_a.json", [
        order(1021, "C018", "2026-01-15", 120.00, "US", promo_code="NEWYEAR"),
        order(1022, "C019", "2026-01-15", 310.00, "EU", promo_code="NEWYEAR"),
        order(1023, "C020", "2026-01-16", 85.50, "APAC", promo_code=None),
        order(1024, "C021", "2026-01-16", 2750.00, "US", promo_code="VIP"),
        order(1025, "C022", "2026-01-17", 42.00, "EU", promo_code=None),
    ])


# COMMAND ----------

# -----------------------------------------------------------------------------
# CSV variant — used by the COPY INTO examples
# -----------------------------------------------------------------------------
def write_csv():
    print("CSV — for the COPY INTO demo")
    rows = [
        "order_id,customer_id,order_date,amount,region",
        "2001,C101,2026-02-01,199.00,US",
        "2002,C102,2026-02-01,49.95,EU",
        "2003,C103,2026-02-02,1250.00,US",
        "2004,C104,2026-02-02,17.25,APAC",
        "2005,C105,2026-02-03,880.00,EU",
    ]
    path = f"{ORDERS_CSV}/orders_batch1.csv"
    with open(path, "w") as f:
        f.write("\n".join(rows) + "\n")
    print(f"  wrote  5 records -> {os.path.basename(path)}")


# COMMAND ----------

# -----------------------------------------------------------------------------
# reset — clears the landing zone so you can start the whole lab over
#
# NOTE this does NOT clear Auto Loader checkpoints. Deleting landing files
# while keeping the checkpoint means already-seen paths stay "processed".
# To truly start over, also clear the checkpoints volume (the ingestion
# scripts print its exact path).
# -----------------------------------------------------------------------------
def reset():
    for d in (ORDERS_JSON, ORDERS_CSV):
        if os.path.exists(d):
            shutil.rmtree(d)
            os.makedirs(d, exist_ok=True)
            print(f"  cleared {d}")
    print("\n  Landing zone cleared.")
    print("  Remember to clear checkpoints too, or Auto Loader will still")
    print("  consider the old file paths already processed.")


# COMMAND ----------

WAVES = {"1": [wave_1], "2": [wave_2], "3": [wave_3]}

if WAVE == "reset":
    reset()
elif WAVE == "all":
    wave_1(); wave_2(); wave_3(); write_csv()
else:
    for fn in WAVES[WAVE]:
        fn()
    if WAVE == "1":
        write_csv()

# COMMAND ----------

# -----------------------------------------------------------------------------
# Summary — what is now sitting in the landing zone
# -----------------------------------------------------------------------------
json_files = sorted(os.listdir(ORDERS_JSON)) if os.path.exists(ORDERS_JSON) else []
csv_files = sorted(os.listdir(ORDERS_CSV)) if os.path.exists(ORDERS_CSV) else []

total = 0
for fn in json_files:
    with open(f"{ORDERS_JSON}/{fn}") as f:
        total += sum(1 for _ in f)

print("\n" + "=" * 62)
print(f"  JSON files : {len(json_files)}  ({', '.join(json_files) or 'none'})")
print(f"  JSON rows  : {total}")
print(f"  CSV files  : {len(csv_files)}")
print("=" * 62)
print(f"\n  JSON path : {ORDERS_JSON}")
print(f"  CSV  path : {ORDERS_CSV}")
print("\n  Expected cumulative JSON rows: wave1=10  wave1+2=20  wave1+2+3=25")

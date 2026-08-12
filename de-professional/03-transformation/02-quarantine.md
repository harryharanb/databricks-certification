# 3.2 — Quarantining bad data ⭐

> **Objective:** "Develop a **quarantining process** for bad data with Lakeflow Spark Declarative Pipelines, **or autoloader in classic jobs**."

The Associate teaches the *mechanisms* — expectations and `_rescued_data`. The Professional asks for a **process**: bad records isolated, visible, and actionable rather than dropped.

---

## Why drop isn't enough ⭐

| Approach | Bad records |
|---|---|
| `expect` (warn) | ⚠️ **Written to the target** — they contaminate downstream |
| `expect_or_drop` | Excluded, **count logged** — but the records themselves are gone |
| `expect_or_fail` | Pipeline halts — one bad row stops everything |
| ⭐ **Quarantine** | ⭐ **Diverted to a separate table** — good data flows, bad data is inspectable |

⭐⭐ **Quarantine keeps the pipeline running *and* keeps the evidence.** Dropping tells you a count; quarantine tells you which records, from which file, and why — which is what you need to fix the source.

> Expectation actions: [`../../de-associate/03-transformation/08-data-quality.md`](../../de-associate/03-transformation/08-data-quality.md)

---

## Pattern 1 — Pipelines: invert the expectation ⭐

The idiomatic approach is **two tables with complementary conditions**:

```python
from pyspark import pipelines as dp
from pyspark.sql.functions import col, expr, current_timestamp

RULES = {
    "valid_order_id": "order_id IS NOT NULL",
    "valid_amount":   "amount >= 0",
    "known_region":   "region IN ('US','EU','APAC')",
}
VALID   = " AND ".join(RULES.values())
INVALID = f"NOT({VALID})"

@dp.table(name="silver_orders")
@dp.expect_all_or_drop(RULES)              # ⭐ good data, bad dropped
def silver_orders():
    return dp.read_stream("bronze_orders").filter(expr(VALID))

@dp.table(name="quarantine_orders")        # ⭐ the same rows, kept
def quarantine_orders():
    return (dp.read_stream("bronze_orders")
              .filter(expr(INVALID))
              .withColumn("_quarantined_at", current_timestamp())
              .withColumn("_failed_rules", expr(
                  " || ".join(f"CASE WHEN NOT({c}) THEN '{n};' ELSE '' END"
                              for n, c in RULES.items()))))
```

⭐ **Define the rules once and derive both branches.** Hand-maintaining two condition lists guarantees they drift apart, and the drift is silent — records matching neither branch vanish.

⭐ **`_failed_rules` is what makes it actionable.** Knowing a row failed is half the information; knowing *which rule* is the half that lets someone fix it.

---

## Pattern 2 — Auto Loader in classic jobs ⭐

Without pipelines, `_rescued_data` does the schema-level work and a filter does the rest:

```python
bronze = (spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)
    .option("cloudFiles.inferColumnTypes", "true")
    .load(SOURCE))

VALID = "order_id IS NOT NULL AND amount >= 0 AND region IN ('US','EU','APAC')"

# clean: schema matched AND business rules pass
(bronze.filter(col("_rescued_data").isNull() & expr(VALID))
       .writeStream.option("checkpointLocation", f"{CP}/clean")
       .trigger(availableNow=True).toTable("silver_orders"))

# quarantine: everything else
(bronze.filter(col("_rescued_data").isNotNull() | expr(f"NOT({VALID})"))
       .withColumn("_source_file", col("_metadata.file_path"))
       .writeStream.option("checkpointLocation", f"{CP}/quarantine")
       .trigger(availableNow=True).toTable("quarantine_orders"))
```

⚠️ **Two writes means two checkpoints.** Sharing one silently loses records — each stream tracks its own progress.

⭐ **Two categories of bad, not one:**

| Category | Detected by |
|---|---|
| ⭐ **Schema mismatch** — missing column, type/case mismatch | **`_rescued_data`** (Auto Loader, automatic) |
| ⭐ **Business rule violation** — negative amount, unknown region | **Your filter** |

Both belong in quarantine; only the first is free.

---

## Making it a process ⭐

A quarantine table nobody reads is just a slower drop.

| Element | Implementation |
|---|---|
| ⭐ **Alerting** | **SQL Alert** on quarantine row count → [`../05-monitoring-alerting/04-sql-alerts.md`](../05-monitoring-alerting/04-sql-alerts.md) |
| ⭐ **Metrics** | Expectation metrics in the **pipeline event log** → [`../05-monitoring-alerting/02-pipeline-event-logs.md`](../05-monitoring-alerting/02-pipeline-event-logs.md) |
| **Traceability** | `_source_file`, `_quarantined_at`, `_failed_rules` |
| ⭐ **Reprocessing** | Fix the source, replay from bronze — possible because bronze is **append-only** |
| **Retention** | Quarantine data is often PII — apply the retention policy |

⭐⭐ **Reprocessing is why bronze must stay append-only.** Once the upstream bug is fixed you replay from raw. If bronze had been mutated in place, the original records are gone and the quarantine is all you have.

> [`../02-ingestion/01-append-only-pipelines.md`](../02-ingestion/01-append-only-pipelines.md)

---

## Choosing an action

| Situation | Action |
|---|---|
| Bad rows must not reach the target, but keep them | ⭐ **Quarantine** (drop + parallel table) |
| Bad rows must not reach the target, count is enough | `expect_or_drop` |
| A violation means the data is untrustworthy | `expect_or_fail` |
| Track quality without changing behaviour | `expect` (warn) ⚠️ **writes them** |
| Schema surprises, unknown shape | ⭐ **`_rescued_data`** |

---

## 🔑 Remember

- ⭐⭐ **Quarantine = drop from the target AND keep in a parallel table** — the pipeline survives, the evidence survives
- ⭐ **Define rules once, derive valid and invalid** — two hand-maintained lists drift silently
- ⭐ Record **which rule failed** and the **source file** — that's what makes it actionable
- **Pipelines:** `expect_all_or_drop` on the good table + an inverted-filter quarantine table
- **Classic jobs:** filter on **`_rescued_data`** plus your business rules
- ⚠️ **Two output streams need two checkpoints**
- ⭐ **Two categories of bad data:** schema mismatch (`_rescued_data`, automatic) and business-rule violations (your filter)
- ⭐ Wire quarantine to a **SQL Alert** — an unread quarantine table is just a slow drop
- ⭐⭐ **Reprocessing depends on bronze being append-only**

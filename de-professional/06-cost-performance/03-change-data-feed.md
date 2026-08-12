# 6.3 — Change Data Feed ⭐⭐

> **Objective:** "Apply **Change Data Feed (CDF)** to address **specific limitations of streaming tables** and **enhance latency**."
>
> Source: [Change data feed](https://docs.databricks.com/aws/en/delta/delta-change-data-feed)

⭐ **Note the objective's framing** — CDF isn't presented as a general feature but as the answer to a specific problem: streaming tables can't do everything.

---

## Two flavours ⭐

| | ⭐ **Automatic CDF** | **Legacy CDF** |
|---|---|---|
| Changes computed | ⭐ **At query time** | ⭐ **Materialized during writes** |
| Configuration | ⭐ **None** | `delta.enableChangeDataFeed = true` |
| Requires | **DBR 18 LTS+**, and **row tracking** (Delta) or **Iceberg v3** in UC | Any recent DBR |
| Write overhead | None | ⚠️ Change data written on every commit |

```sql
-- legacy CDF
CREATE TABLE student (id INT, name STRING, age INT)
TBLPROPERTIES (delta.enableChangeDataFeed = true);

ALTER TABLE myDeltaTable SET TBLPROPERTIES (delta.enableChangeDataFeed = true);

-- migrate legacy -> automatic
ALTER TABLE t UNSET TBLPROPERTIES ('delta.enableChangeDataFeed');
```

⭐ **Automatic CDF depends on row tracking** — the same table property that materialized view incremental refresh needs. Enabling row tracking once buys both.

> [`../../deep-dives/01-mv-incremental-refresh.md`](../../deep-dives/01-mv-incremental-refresh.md)

---

## The three metadata columns ⭐⭐

| Column | Type | Values |
|---|---|---|
| ⭐ **`_change_type`** | String | ⭐ **`insert` · `update_preimage` · `update_postimage` · `delete`** |
| **`_commit_version`** | Long | The Delta log version containing the change |
| **`_commit_timestamp`** | Timestamp | When the commit occurred |

⭐⭐ **An `UPDATE` produces TWO rows** — `update_preimage` (before) and `update_postimage` (after). Count rows in a change feed without filtering and updates are double-counted.

```sql
-- current state of changed rows only
SELECT * FROM table_changes('orders', 100, 110)
WHERE _change_type IN ('insert', 'update_postimage');
```

---

## Reading changes

```sql
-- batch, by version
SELECT * FROM table_changes('tableName', 0, 10);

-- by timestamp: 'yyyy-MM-dd HH:mm:ss.SSS'
SELECT * FROM table_changes('tableName', '2026-01-01 00:00:00.000', '2026-01-02 00:00:00.000');
```

```python
# streaming
spark.readStream.option("readChangeFeed", "true").table("myTable")
```

---

## ⭐⭐ The streaming table limitation CDF addresses

Two related constraints make CDF necessary rather than merely nice:

1. **Streaming reads require an append-only source.** A table receiving updates or deletes can't be streamed from directly.
2. ⭐ **`AUTO CDC` targets cannot be streamed from at all** — "downstream processes must read their **change feeds** instead."

```
   CDC events ──► BRONZE (append-only) ──► AUTO CDC ──► dim_customer
                                                            │
                                              ⚠️ cannot stream from this
                                                            │
                                                            ▼
                                              ⭐ read its CHANGE FEED
                                                            │
                                                            ▼
                                                     downstream gold
```

⭐⭐ **This is the whole point of the objective.** Build a dimension with `AUTO CDC` and you've created something no downstream stream can consume — unless it reads the change feed. CDF is what makes SCD dimensions composable into a wider streaming pipeline.

> [`../01-python-and-testing/04-auto-cdc.md`](../01-python-and-testing/04-auto-cdc.md) · [`../02-ingestion/01-append-only-pipelines.md`](../02-ingestion/01-append-only-pipelines.md)

---

## "Enhance latency" ⭐

The alternative to CDF is recomputing downstream from the full table on each run. CDF means processing **only what changed**:

| Without CDF | With CDF |
|---|---|
| Full scan of the source | ⭐ **Only changed rows** |
| Latency scales with **table size** | ⭐ Latency scales with **change volume** |
| Cost grows as the table grows | Cost tracks churn |

⭐ On a large, slowly-changing table that difference is orders of magnitude — which is what "enhance latency" means here.

---

## Use cases

- ⭐ **Incremental ETL** — process only modified rows
- **Audit trails** — track modifications for compliance
- **Replication** — sync changes to downstream systems

---

## ⚠️ Limitations

| Limitation | Consequence |
|---|---|
| ⚠️ **Non-additive schema changes** | Change data **isn't queryable across** column renames, drops or type changes |
| ⚠️ **Row filters / column masks** | ⭐ **Incompatible with CDF** |
| External Iceberg clients | Cannot access automatic CDF |
| Multi-statement transactions | Unsupported with automatic CDF if the source was modified |
| ⚠️ **Materialized views** | ⭐ **You cannot read a change data feed from a materialized view** |

> ⭐⭐ **The row-filter incompatibility is a real design constraint.** A table with column masks for PII protection **cannot** expose a change feed — so a CDF-driven incremental pipeline and column-level masking on the same table are mutually exclusive. Mask downstream instead.
>
> [`../07-security-compliance/02-pii-pipelines.md`](../07-security-compliance/02-pii-pipelines.md)

---

## 🔑 Remember

- ⭐ **Automatic CDF** (DBR 18 LTS+, needs **row tracking**) computes changes **at query time**; **legacy CDF** materializes them on write
- ⭐⭐ Three columns: **`_change_type`**, **`_commit_version`**, **`_commit_timestamp`**
- ⭐⭐ **An `UPDATE` yields TWO rows** — `update_preimage` and `update_postimage`
- Read with **`table_changes(name, start, end)`** or **`.option("readChangeFeed", "true")`**
- ⭐⭐ **CDF exists here because you cannot stream from an `AUTO CDC` target** — downstream reads the change feed
- ⭐ **Latency scales with change volume, not table size**
- ⚠️ **Incompatible with row filters and column masks**
- ⚠️ Not queryable across **non-additive schema changes**; ⭐ **cannot read CDF from a materialized view**

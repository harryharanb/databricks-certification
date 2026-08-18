# Read/write APIs and merge targets — what can actually write where

> ### 📎 Partly exam material, unlike the other deep dives
>
> Sections 1–5 (**the read/write API surface, Auto Loader, streaming tables**) are
> squarely **Domain 2 and Domain 3** content, and the exam-scoped versions live in
> [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) and
> [`../de-associate/notebooks/pyspark-reference.py`](../de-associate/notebooks/pyspark-reference.py).
>
> Sections 6–9 (**`skipChangeCommits`, `foreachBatch` + `MERGE`, `AUTO CDC`, SCD**) are
> **Professional** scope — see [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md).
>
> It lives here because the *question it answers* spans both tracks and neither folder
> owns it. Use it as a reference; don't let sections 6–9 eat Associate study time.

**Extends:** [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md) · [`../de-associate/02-ingestion/02-auto-loader.md`](../de-associate/02-ingestion/02-auto-loader.md) · [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md) · related: [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md), [`../lakehouse/src/ingestion/`](../lakehouse/src/ingestion/) (working code)

---

The question this answers: *`spark.read`, `spark.readStream`, `df.write`, `df.writeStream`, `cloudFiles`, streaming tables, `AUTO CDC` — which of these can write where, and is a streaming target always append-only?*

The short version: **append-only is a constraint on sources, never on targets.**

---

## 1. There is no `spark.write` ⭐

Reads and writes hang off **different objects**, and that asymmetry explains the whole API:

| Direction | Entry point | Why |
|---|---|---|
| **Read** | `spark.read` / `spark.readStream` | No DataFrame exists yet — you ask the *session* to make one |
| **Write** | `df.write` / `df.writeStream` | You already have a DataFrame — you tell *it* where to go |

```python
spark.read...          # ✅ SparkSession → DataFrame
df.write...            # ✅ DataFrame → storage
spark.write...         # ❌ does not exist
```

Four quadrants: `spark.read` · `spark.readStream` · `df.write` · `df.writeStream`.

---

## 2. One skeleton, four terminal methods ⭐

Every quadrant has the same shape. Only the **terminal method** changes.

```python
# READ                                    # WRITE
spark.read                                df.write
  .format("delta")                          .format("delta")
  .schema(schema)        # read-only        .mode("append")      # write-only
  .option("k", "v")                         .option("k", "v")
  .load(path)            # ← terminal       .save(path)          # ← terminal
```

⭐ **The terminal method encodes both batch-vs-stream and path-vs-table:**

| | → path | → table |
|---|---|---|
| **batch read** | `.load(path)` | `.table("cat.sch.tbl")` |
| **stream read** | `.load(path)` | `.table("cat.sch.tbl")` |
| **batch write** | `.save(path)` | ⭐ **`.saveAsTable(...)`** |
| **stream write** | ⭐ **`.start(path)`** | ⭐ **`.toTable(...)`** |

The two irregular ones: batch-to-table is **`saveAsTable`** (not `saveTable`), and streaming writes use **`start`/`toTable`** — never `save`.

---

## 3. `mode()` vs `outputMode()` ⚠️

Similar names, unrelated meanings. A classic exam distractor.

```python
# BATCH — what to do with data ALREADY at the destination
df.write.mode("append")        # add to it
        .mode("overwrite")     # replace it
        .mode("error")         # fail if it exists   (default; alias "errorifexists")
        .mode("ignore")        # silently skip if it exists

# STREAMING — which RESULT ROWS to emit per micro-batch
df.writeStream.outputMode("append")     # only new rows (default)
              .outputMode("complete")   # entire result table each batch — aggregations only
              .outputMode("update")     # only rows that changed this batch
```

⭐ **`mode()` is about the destination's existing data. `outputMode()` is about which rows the query emits.** A streaming write has no `mode()`; a batch write has no `outputMode()`.

### What each quadrant requires

| | batch read | stream read | batch write | stream write |
|---|---|---|---|---|
| `.schema()` | optional (inferred) | ⭐ **usually required** ¹ | n/a | n/a |
| `.mode()` | n/a | n/a | optional | ❌ invalid |
| `.outputMode()` | n/a | n/a | ❌ invalid | optional (default `append`) |
| `checkpointLocation` | n/a | n/a | n/a | ⭐ **required** |
| `.trigger()` | n/a | n/a | n/a | optional |

¹ Streaming can't scan data to infer a schema — **except Auto Loader**, which infers it and persists it to `cloudFiles.schemaLocation`. That is a large part of why Auto Loader exists.

⚠️ **Give every stream its own checkpoint directory.** Sharing one between two queries corrupts both.

---

## 4. Source by source

### Files

```python
spark.read.format("csv").option("header", "true").load("/Volumes/c/s/v/data/")
spark.read.csv("/Volumes/c/s/v/data/", header=True)          # identical shortcut

df.write.format("parquet").mode("overwrite").save("/Volumes/c/s/v/out/")
```

⭐ On Databricks the default format is **`delta`** (`spark.sql.sources.default`), so a bare `.load(path)` / `.save(path)` means Delta. In open-source Spark that default is **Parquet**.

### Tables

```python
spark.read.table("cat.sch.tbl")                      # all three equivalent
spark.table("cat.sch.tbl")
spark.read.format("delta").table("cat.sch.tbl")

df.write.mode("append").saveAsTable("cat.sch.tbl")                        # batch
df.writeStream.option("checkpointLocation", cp).toTable("cat.sch.tbl")    # stream
```

### Auto Loader — `readStream` only ⭐

There is no `spark.read.format("cloudFiles")`. Note that `format` is `cloudFiles` and the **real** file type moves into an option:

```python
(spark.readStream
   .format("cloudFiles")                              # ← not "json"
   .option("cloudFiles.format", "json")               # ← the real format lives here
   .option("cloudFiles.schemaLocation", schema_path)  # ← required
   .option("cloudFiles.inferColumnTypes", "true")     # ← ⚠️ defaults to FALSE (all strings)
   .load(source_path))
```

⭐ The batch/SQL counterpart is **`read_files`**, which defaults `inferColumnTypes` to **`true`** — same idea, **opposite default**.

### Kafka — batch *and* stream

```python
(spark.readStream.format("kafka")
   .option("kafka.bootstrap.servers", "host:9092")
   .option("subscribe", "topic1,topic2")        # or subscribePattern / assign
   .option("startingOffsets", "earliest")       # stream default: latest · batch default: earliest
   .load())                                     # ← .load() with NO argument

df.select(col("key").cast("string"), col("value").cast("string"))   # ⚠️ payload is BINARY
```

Fixed schema: `key, value, topic, partition, offset, timestamp, timestampType`. Writing back needs a `value` column (optionally `key`, `topic`).

### JDBC — batch only

```python
spark.read.format("jdbc").option("url", ...).option("dbtable", ...).load()
```

⭐ **`.load()` takes a path only for path-based sources.** Kafka and JDBC get everything from options, so they call bare `.load()`.

---

## 5. `cloudFiles` is a source, never a sink ⭐

```python
spark.readStream.format("cloudFiles")   # ✅ the only valid position
df.writeStream.format("cloudFiles")     # ❌ no such sink
```

**Why:** Auto Loader is a **file-discovery engine** — its job is tracking which files it has already seen, in RocksDB state under the checkpoint. Writing has nothing to discover, so the concept doesn't exist on the write side.

⚠️ Auto Loader's append-only nature is about **file discovery**, not about the sink. See [`../lakehouse/src/ingestion/autoloader/a_pyspark_cloudfiles.py`](../lakehouse/src/ingestion/autoloader/a_pyspark_cloudfiles.py): it reads with `cloudFiles` and writes with a plain `.toTable()`. The two sides are unrelated.

### The complete `writeStream` sink list

| `format(...)` | Writes to | Notes |
|---|---|---|
| `"delta"` | cloud storage or table | ⭐ the default choice |
| `"parquet"` `"orc"` `"json"` `"csv"` `"text"` | cloud storage | file sink — ⚠️ **append mode only** |
| `"kafka"` | Kafka topic | needs a `value` column |
| `"console"` / `"memory"` | driver / temp view | debugging |
| `foreach` / `foreachBatch` | anything you code | ⭐ the escape hatch — a **method**, not a `format` |

### Writing to cloud storage

```python
# batch
df.write.format("delta").mode("overwrite").save("s3://bucket/path/")

# stream
(df.writeStream.format("delta").outputMode("append")
   .option("checkpointLocation", "s3://bucket/_checkpoints/job1/")
   .trigger(availableNow=True)
   .start("s3://bucket/path/"))
```

⚠️ **The non-Delta file sink writes a hidden `_spark_metadata` log** alongside the data for exactly-once guarantees. Anything reading that directory as plain files — a batch Spark read, another engine — ignores that log and can return duplicates or partial files. Delta has no such split-brain. This is the practical reason to use `format("delta")`.

⭐ Under Unity Catalog, prefer writing to a **table** over a path: you get governance, lineage and `OPTIMIZE`/`VACUUM` for free. Direct path writes need an **external location** with `WRITE FILES`, or a **volume** for non-tabular data.

---

## 6. Append-only is a *source* constraint ⚠️

This is where the confusion usually sits. Reading **from** a Delta table, the stream requires an append-only source — updates or deletes upstream fail the stream. Three options, which differ in a way worth knowing precisely:

| Option | Behaviour |
|---|---|
| `ignoreDeletes` | Skips commits that delete whole partitions. Stream survives. |
| `ignoreChanges` (legacy) | ⚠️ **Re-emits the rewritten files** — unchanged rows reappear as duplicates; you must dedupe downstream. |
| ⭐ `skipChangeCommits` | **Skips change commits entirely** — you never see the update/delete. Supersedes `ignoreChanges`. |

⚠️ **The trap:** `ignoreChanges` does *not* mean "ignore the changes." It means "don't fail, and hand you the rewritten files" — which is exactly why it was superseded by the more honestly-named `skipChangeCommits`.

⚠️ `skipChangeCommits` means downstream **keeps the deleted row** — which is why [`../de-professional/07-security-compliance/03-purging-retention.md`](../de-professional/07-security-compliance/03-purging-retention.md) treats it as a GDPR problem rather than a fix.

---

## 7. Targets are *not* append-only ⭐

`outputMode("append")` describes **which result rows the query emits**, not what the sink does to the table. Two things break the assumption:

**`outputMode("complete")`** — even the plain Delta sink isn't append-only. Complete mode **overwrites the entire table** each batch (aggregations only).

**`foreachBatch`** — bypasses the sink contract entirely. You get a normal batch DataFrame and write it however you like, including `MERGE`:

```python
from delta.tables import DeltaTable
from pyspark.sql.window import Window
from pyspark.sql.functions import col, row_number

def upsert_scd1(batch_df, batch_id):
    # ⚠️ MERGE fails if two source rows match the same target row.
    # A micro-batch routinely carries 2+ changes for one key — dedupe to latest FIRST.
    latest = (batch_df
        .withColumn("rn", row_number().over(
            Window.partitionBy("id").orderBy(col("ts").desc())))
        .filter("rn = 1").drop("rn"))

    (DeltaTable.forName(spark, "cat.sch.silver").alias("t")
        .merge(latest.alias("s"), "t.id = s.id")
        .whenMatchedUpdateAll()          # SCD Type 1 — overwrite in place
        .whenNotMatchedInsertAll()
        .execute())

(spark.readStream.format("delta").table("cat.sch.bronze")
    .writeStream
    .foreachBatch(upsert_scd1)
    .option("checkpointLocation", cp)
    .trigger(availableNow=True)
    .start())
```

⚠️ **The dedupe step is the part people skip.** `MERGE` throws *"Cannot perform Merge as multiple source rows matched…"* when a batch carries two changes for one key — normal in CDC, not an edge case.

So **streaming → `MERGE` → SCD Type 1 on a business key is fully supported.** It's the standard silver-layer pattern, and nothing stops you pointing it straight at an Auto Loader read — the bronze hop is a design convention (replayability, cheap reprocessing), not a technical requirement.

---

## 8. The SQL side: streaming tables and flows ⭐

### `AS SELECT … FROM STREAM(…)` **is** append-only

`STREAM()` marks the source as an incremental read, and the CTAS form creates an implicit **append flow**. No key, no matching, no update path:

```sql
CREATE OR REFRESH STREAMING TABLE bronze_orders
AS SELECT * FROM STREAM read_files('/Volumes/c/s/v/raw/', format => 'json');
```

### `AUTO CDC INTO` supplies the merge

Not reachable through the CTAS form. Declare the target **with no query**, then attach a flow:

```sql
-- 1. target streaming table — note: NO query body
CREATE OR REFRESH STREAMING TABLE dim_customer;

-- 2. a separate flow supplies merge semantics
CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes)
KEYS (customer_id)              -- the business key
SEQUENCE BY updated_at          -- resolves out-of-order events
APPLY AS DELETE WHEN operation = 'DELETE'
STORED AS SCD TYPE 1;           -- TYPE 2 adds __START_AT / __END_AT
```

This is the declarative equivalent of §7's `foreachBatch` + `MERGE`, and `SEQUENCE BY` handles the within-batch dedupe you'd otherwise hand-write.

### Two constraints worth memorising ⚠️

⭐ **A streaming table cannot have both an `AS SELECT` body and an `AUTO CDC` flow.** One or the other. Converting an existing append table means redeclaring it empty and attaching a flow.

⭐ **`AUTO CDC` is Lakeflow-pipeline-only.** Per the docs: *"The `AUTO CDC` APIs are not supported by Apache Spark Declarative Pipelines."* Not available as ad-hoc SQL in a warehouse or notebook, and not in open-source SDP.

### The three SQL shapes

| Syntax | Semantics | Keys? |
|---|---|---|
| `CREATE STREAMING TABLE x AS SELECT … FROM STREAM(src)` | **append only** | ✗ |
| `CREATE OR REFRESH STREAMING TABLE x;` + `CREATE FLOW … AUTO CDC INTO x` | **merge / upsert** | ✅ `KEYS` |
| `CREATE MATERIALIZED VIEW x AS SELECT …` | full recompute | ✗ (no key concept) — see [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md) |

### Multiple append flows into one target

Append flows aren't limited to one per table — the standard pattern for unioning sources or backfilling history without a full refresh:

```sql
CREATE OR REFRESH STREAMING TABLE events;

CREATE FLOW eu_events AS INSERT INTO events BY NAME
  SELECT * FROM STREAM(eu_source);

CREATE FLOW us_events AS INSERT INTO events BY NAME
  SELECT * FROM STREAM(us_source);
```

⭐ **The mental model: a streaming table is a *target*, and flows supply it.** The CTAS form is sugar for "one append flow." Swap the flow type and you get merge semantics — the table itself was never the append-only part.

---

## 9. Transforming inside a flow, and soft deletes ⭐

### Transformations go in a view, not inside `stream()`

`stream()` takes a **relation** — a table or view name. The documented pattern is an intermediate view that does the derivation:

```sql
-- transformation lives here
CREATE OR REFRESH TEMPORARY STREAMING VIEW customer_changes_enriched AS
SELECT
  customer_id,
  name,
  email,
  updated_at,
  operation,
  CASE WHEN operation = 'DELETE' THEN 'Y' ELSE 'N' END AS dlt_ind,
  current_timestamp() AS ingested_at
FROM STREAM(bronze.customer_changes);

CREATE OR REFRESH STREAMING TABLE dim_customer;

CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes_enriched)
KEYS (customer_id)
SEQUENCE BY updated_at
COLUMNS * EXCEPT (operation)      -- keep dlt_ind, drop the raw op code
STORED AS SCD TYPE 1;
-- note: NO "APPLY AS DELETE WHEN" ← this is what makes it a soft delete
```

⭐ **`COLUMNS * EXCEPT (…)`** is how you shape the target so it isn't a mirror of the source.

### Soft delete = omitting `APPLY AS DELETE WHEN` ⭐

`APPLY AS DELETE WHEN` is **optional**. Omit it and a `DELETE` event becomes an ordinary upsert — so a derived `dlt_ind = 'Y'` updates the row in place.

| Config | A delete event does |
|---|---|
| `APPLY AS DELETE WHEN operation = 'DELETE'` | **hard delete** — row removed |
| *(clause omitted)* + derived flag | **soft delete** — row updated, `dlt_ind = 'Y'` |

### ⚠️ The trap this walks into

**Many CDC formats send `NULL` for non-key columns on a delete event** — Debezium's `after` image is null for deletes, and several other feeds behave the same way.

Under SCD Type 1 an upsert writes *all* projected columns, so a null delete payload gives you:

```
customer_id = 42, name = NULL, email = NULL, dlt_ind = 'Y'   ← row kept, data destroyed
```

With `APPLY AS DELETE WHEN` this never surfaces — the row is removed rather than overwritten — which is why the problem stays hidden until production.

**The fix belongs in the view**, where the transformation already is:

```sql
CREATE OR REFRESH TEMPORARY STREAMING VIEW customer_changes_enriched AS
SELECT
  customer_id,
  COALESCE(after_name,  before_name)  AS name,   -- fall back to the BEFORE image
  COALESCE(after_email, before_email) AS email,
  updated_at,
  CASE WHEN operation = 'DELETE' THEN 'Y' ELSE 'N' END AS dlt_ind
FROM STREAM(bronze.customer_changes);
```

⚠️ **Check what your feed actually emits before relying on this.** If it carries no before-image, soft delete via `AUTO CDC` isn't viable — fall back to `foreachBatch` + `MERGE` with an explicit `whenMatchedUpdate(set = {"dlt_ind": "'Y'"})` that touches only the flag.

### Two downstream consequences

⚠️ **You cannot stream directly from an `AUTO CDC` target** — downstream consumers read its **change data feed** instead. A naive *CDC into silver → stream silver into gold* medallion design does not work.

⚠️ **Soft-deleted rows remain present**, so every downstream reader must remember `WHERE dlt_ind = 'N'`. That is the real cost of soft delete — worth a filtered view over the target so the filter isn't optional.

---

## 🔑 Takeaways

- ⭐ **`spark.write` does not exist** — reads hang off the session, writes off the DataFrame
- ⭐ Terminal methods: `load` / `table` · `save` / **`saveAsTable`** · **`start`** / **`toTable`**
- ⚠️ **`mode()` ≠ `outputMode()`** — destination state vs. which rows are emitted
- ⭐ **Streaming writes require `checkpointLocation`**, one per query
- ⭐ **`cloudFiles` is a source, never a sink** — it's a file-discovery engine
- ⚠️ Auto Loader hides the real format in **`cloudFiles.format`**; `inferColumnTypes` defaults **false** (vs. `read_files` **true**)
- ⚠️ The non-Delta file sink writes **`_spark_metadata`** — batch readers of that path can see duplicates
- ⭐⭐ **Append-only constrains SOURCES, not TARGETS** — Delta streaming sources and Auto Loader discovery
- ⚠️ `ignoreChanges` **re-emits rewritten files**; `skipChangeCommits` **skips them entirely** and keeps deleted rows downstream
- ⭐ **`foreachBatch` + `MERGE` is the general escape hatch** — dedupe within the batch first or `MERGE` throws
- ⭐ **`CREATE STREAMING TABLE … AS SELECT FROM STREAM()` is append-only; `AUTO CDC INTO` is the merge** — and a table can't have both
- ⚠️ **`AUTO CDC` requires a Lakeflow pipeline** — not ad-hoc SQL, not open-source SDP
- ⭐ Transform in an intermediate **view**; shape the target with **`COLUMNS * EXCEPT`**
- ⭐ **Soft delete = omit `APPLY AS DELETE WHEN`** — but ⚠️ null delete payloads will wipe the row's columns
- ⚠️ **`AUTO CDC` targets cannot be streamed from** — downstream reads the change data feed

---

## What could not be verified

- ⚠️ **Whether `stream()` accepts an inline `SELECT` subquery** rather than a table/view name. The docs show only relation arguments and use intermediate views in every example, so this page uses the view pattern. Not confirmed either way.
- ⚠️ **Exact behaviour when `APPLY AS DELETE WHEN` is omitted but the source contains delete events.** The docs state the clause is optional but do not specify the default. The soft-delete behaviour described here follows from upsert semantics and is **not** an explicitly documented guarantee — test it before relying on it.
- ⚠️ **The `CREATE OR REFRESH TEMPORARY STREAMING VIEW` keyword form** was not validated against a running pipeline; older material uses `CREATE TEMPORARY STREAMING LIVE VIEW` (the `LIVE` keyword has since been dropped).

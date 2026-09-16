# Read/write APIs and merge targets — what can actually write where

> ### 📎 Partly exam material, unlike the other deep dives
>
> Sections 1–5 (**the read/write API surface, Auto Loader, streaming tables**) are
> squarely **Domain 2 and Domain 3** content, and the exam-scoped versions live in
> [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) and
> [`../de-associate/notebooks/pyspark-reference.py`](../de-associate/notebooks/pyspark-reference.py).
>
> Sections 6–7 (**`skipChangeCommits`, `foreachBatch` + `MERGE`, SCD Type 1**) are
> **Professional** scope — see [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md).
>
> It lives here because the *question it answers* spans both tracks and neither folder
> owns it. Use it as a reference; don't let sections 6–7 eat Associate study time.
>
> ➡️ **The SQL/declarative half moved out** to [`04-streaming-tables.md`](04-streaming-tables.md) —
> streaming tables, `CREATE FLOW`, `AUTO CDC`, backfills and soft deletes.

**Extends:** [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md) · [`../de-associate/02-ingestion/02-auto-loader.md`](../de-associate/02-ingestion/02-auto-loader.md) · [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md) · related: [`04-streaming-tables.md`](04-streaming-tables.md) (the declarative SQL half), [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md), [`../lakehouse/src/ingestion/`](../lakehouse/src/ingestion/) (working code)

---

The question this answers: *`spark.read`, `spark.readStream`, `df.write`, `df.writeStream`, `cloudFiles` — which of these can write where, and is a streaming target always append-only?*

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

## 8. The SQL side moved out ➡️

Everything about **streaming tables, `CREATE FLOW`, `AUTO CDC`, backfills and soft
deletes** now lives in its own page:

### ➡️ [`04-streaming-tables.md`](04-streaming-tables.md)

**Why the split:** this page answers *"which API can write where"* and the answer
divides cleanly in two. Sections 1–7 above are the **DataFrame API** half — ending
at `foreachBatch` + `MERGE`, the general escape hatch. The **declarative SQL** half
turned out to be a subject in its own right: not just `AUTO CDC`, but refresh
scheduling, discovery modes, `ONCE` backfill flows, ad-hoc DML and reset semantics.
Deep dive 4 is now the home for all streaming-table material.

The one sentence to carry across:

> ⭐ **A streaming table is a *target*; flows supply it.**
> `CREATE STREAMING TABLE x AS SELECT … FROM STREAM(src)` is sugar for *one append
> flow* — which is why it's append-only. Swap the flow type (`AUTO CDC INTO`) and the
> same table takes merges. The table was never the append-only part.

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
- ➡️ **The SQL equivalent** — `CREATE STREAMING TABLE`, `CREATE FLOW`, `AUTO CDC INTO`, soft deletes — is in [`04-streaming-tables.md`](04-streaming-tables.md). Same idea: ⭐ **a streaming table is a target and the *flow* is what's append-only**

---

## What could not be verified

Nothing in sections 1–7 is unverified — every claim above is either a documented
behaviour or a directly observable API fact.

➡️ The open questions that used to live here (`stream()` with an inline subquery ·
the default when `APPLY AS DELETE WHEN` is omitted · the `TEMPORARY STREAMING VIEW`
keyword form) moved with their sections to
[`04-streaming-tables.md`](04-streaming-tables.md#what-could-not-be-verified).

# 2.2 — Auto Loader Core ⭐

> **Objective:** Use **Auto Loader** with schema enforcement and schema evolution in batch modes to land data into Unity Catalog–governed tables.

**Auto Loader is the single most testable topic in Domain 2.** Files 02, 03, and 04 together are worth the most study time in this domain.

---

## What Auto Loader is

> "Auto Loader **incrementally and efficiently processes new data files as they arrive in cloud storage** without any additional setup."

- Implemented as a **Structured Streaming source called `cloudFiles`**
- Automatically detects and ingests new files from a cloud directory
- Can **backfill** existing data
- **Scales to millions of files per hour** (and billions of files overall)
- Works in **Python and SQL**, including inside Lakeflow pipelines

---

## How it tracks files — checkpointing

Auto Loader maintains ingestion state in a **checkpoint location** containing a **RocksDB key-value store**.

This mechanism:
- **Persists file metadata** as files are discovered
- Ensures ⭐ **exactly-once processing semantics**
- Enables **recovery from failures** without manual state management
- Allows **resumption from the last checkpoint**

> ⚠️ **Changing the checkpoint location** "effectively means that you have **abandoned the previous stream and started a new stream**" — everything gets reprocessed.

> ⚠️ Store checkpoints in paths **without cloud lifecycle policies**. If retention policies delete checkpoint files, **stream state is corrupted and you must restart from scratch**.

---

## Supported sources and formats

**Storage:** Amazon S3 · Azure Data Lake Storage (ADLS) · Google Cloud Storage · **Unity Catalog volumes** · Azure Blob Storage

**Formats:** `JSON` · `CSV` · `XML` · `PARQUET` · `AVRO` · `ORC` · `TEXT` · `BINARYFILE` (plus pre-compressed variants). Beta support for FILE references (documents, images).

---

## Basic syntax

### Python

```python
(spark.readStream
  .format("cloudFiles")
  .option("cloudFiles.format", "json")
  .option("cloudFiles.schemaLocation", "/Volumes/cat/sch/vol/_schema")
  .load("/Volumes/cat/sch/vol/landing/")
  .writeStream
  .option("checkpointLocation", "/Volumes/cat/sch/vol/_checkpoint")
  .trigger(availableNow=True)
  .toTable("cat.sch.bronze_events"))
```

**The three things every Auto Loader stream needs:**
1. `cloudFiles.format` — the source file format *(required)*
2. `cloudFiles.schemaLocation` — where the inferred schema lives *(required for inference/evolution)*
3. `checkpointLocation` — where ingestion state lives *(on the write side)*

### SQL (via streaming tables)

```sql
CREATE OR REFRESH STREAMING TABLE bronze_events
AS SELECT * FROM STREAM read_files(
  '/Volumes/cat/sch/vol/landing/',
  format => 'json'
);
```

> `read_files` **leverages Auto Loader** under the hood. See `06-streaming-tables.md`.

---

## Key options

| Option | Default | What it does |
|---|---|---|
| `cloudFiles.format` | — | **Required.** avro, binaryFile, csv, json, orc, parquet, text, xml |
| `cloudFiles.schemaLocation` | — | **Required for inference.** Where the inferred schema and its changes are stored |
| `cloudFiles.schemaEvolutionMode` | `addNewColumns` | See `03-schema-evolution.md` |
| `cloudFiles.schemaHints` | — | Override specific inferred types |
| `cloudFiles.inferColumnTypes` | **`false`** | Infer exact types rather than defaulting to string |
| ⭐ `cloudFiles.maxFilesPerTrigger` | **1000** | Max new files per trigger — **hard limit** |
| ⭐ `cloudFiles.maxBytesPerTrigger` | — | Max new bytes per trigger — **soft limit (can be exceeded)** |
| `cloudFiles.includeExistingFiles` | **`true`** | Whether existing files in the path are processed |
| ⭐ `cloudFiles.allowOverwrites` | **`false`** | Whether file changes may overwrite existing data |
| `cloudFiles.backfillInterval` | — | Trigger asynchronous backfills at an interval |
| `cloudFiles.cleanSource` | `OFF` | `MOVE` (archive) or `DELETE` processed files |
| `cloudFiles.maxFileAge` | — | How long a file event is tracked for **deduplication** |
| `cloudFiles.partitionColumns` | — | Hive-style partition columns inferred from directory structure |

---

## Exactly-once & duplicate handling

| Setting | Behavior |
|---|---|
| `allowOverwrites = false` **(default)** | ⭐ "Files are processed **exactly once**" — tracked **by file path** |
| `allowOverwrites = true` | Files may be reprocessed; detection uses **last-modified timestamps**; **you must handle duplicates yourself** |

---

## Triggers — "batch mode"

| Trigger | Behavior |
|---|---|
| ⭐ **`Trigger.AvailableNow`** | Processes all files that arrived **before query start** as a **batch job**, then stops. *This is the "batch mode" the exam objective refers to — use it for scheduled ingestion.* |
| `Trigger.ProcessingTime(interval)` | Continuous micro-batches at a fixed interval |
| `Trigger.Once` | Deprecated — superseded by `AvailableNow` |

> ⚠️ On **serverless compute**, only `AvailableNow` and `Once` work — `ProcessingTime` and `Continuous` are **not supported**. (See Domain 1, `08-serverless-limitations.md`.)

---

## Production practice

- **Databricks recommends running Auto Loader inside Lakeflow pipelines** for production — gives autoscaling compute for cost savings and data quality checks with expectations.
- **Monitoring:** `cloud_files_state` function (DBR 11.3 LTS+) queries file discovery metadata by checkpoint location.
- **Metrics** via the Streaming Query Listener: `numFilesOutstanding` (backlog count), `numBytesOutstanding` (backlog size), `approximateQueueSize` (DBR 10.4 LTS+).
- **`cloudFiles.cleanSource`** (DBR 16.4 LTS+): `MOVE` to cold storage or `DELETE` (enable bucket versioning for soft-deletes).
- **`cloudFiles.maxFileAge`**: use conservatively — **minimum 14 days, Databricks recommends 90 days**. Too low → duplicates or missed files.
- When using **file events**, run the stream **at least every 7 days** to keep incremental discovery working.

---

## 🔑 Remember

- Auto Loader = **Structured Streaming source `cloudFiles`**, processes new files **incrementally**
- State lives in a **checkpoint containing a RocksDB key-value store** → **exactly-once**
- **Changing the checkpoint = starting a brand-new stream** (full reprocess)
- Never put checkpoints where a **lifecycle policy** can delete them
- Required options: **`cloudFiles.format`** + **`cloudFiles.schemaLocation`** + **`checkpointLocation`**
- Files tracked **by file path**; `allowOverwrites=false` (default) ⇒ **exactly once**
- ⭐ **`maxFilesPerTrigger` default 1000, hard limit** · **`maxBytesPerTrigger` is a soft limit**
- ⭐ **`inferColumnTypes` defaults to `false`** — untyped formats come in as **strings**
- ⭐ **`Trigger.AvailableNow` = batch mode** for scheduled incremental ingestion
- Scales to **millions of files per hour**
- Supports **UC volumes** as a source, alongside S3/ADLS/GCS
- Production: run it **inside Lakeflow pipelines**; monitor `numFilesOutstanding`

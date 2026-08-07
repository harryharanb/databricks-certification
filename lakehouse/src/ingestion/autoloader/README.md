# Auto Loader — one engine, four surfaces

Your original list had *auto loader*, *cloudFiles*, *read_files* and *streaming tables* as four separate items. They are not four technologies — they are **one engine exposed at four altitudes**. Grouping them here makes that visible, because every file in this folder ingests **the same landing volume** and should produce **identical row counts**.

```
                    ┌──────────────────────────────────────────┐
   most managed     │  D. Lakeflow pipeline                    │
        ▲           │     @dp.table + cloudFiles               │
        │           │     state, retries, quality handled      │
        │           ├──────────────────────────────────────────┤
        │           │  C. Streaming table                      │
        │           │     CREATE OR REFRESH STREAMING TABLE    │
        │           │     auto-creates a serverless pipeline   │
        │           ├──────────────────────────────────────────┤
        │           │  B. read_files (SQL TVF)                 │
        │           │     STREAM read_files(...)               │
        │           │     "leverages Auto Loader"              │
        │           ├──────────────────────────────────────────┤
        ▼           │  A. cloudFiles (Structured Streaming)    │
   most control     │     spark.readStream.format("cloudFiles")│
                    │     THE ENGINE — everything else wraps it│
                    └──────────────────────────────────────────┘
```

## Files

| File | Surface | Language |
|---|---|---|
| `a_pyspark_cloudfiles.py` | `cloudFiles` Structured Streaming source | PySpark |
| `b_sql_read_files.sql` | `read_files` table-valued function | SQL |
| `c_streaming_table.sql` | `CREATE OR REFRESH STREAMING TABLE` | SQL |
| `d_pipeline_autoloader.py` | Inside a Lakeflow pipeline | PySpark |
| `e_schema_evolution_demo.py` | The `UnknownFieldException` demo | PySpark |

## Which one should you actually use?

| If you need… | Use |
|---|---|
| Full control, custom Spark logic, non-standard sinks | **A — `cloudFiles`** |
| Ad hoc exploration of what's in a landing zone | **B — `read_files`** (batch mode) |
| SQL-only ingestion at scale | **C — streaming table** ← *Databricks' recommendation for SQL users* |
| Production ingest with quality gates and managed retries | **D — pipeline** ← *Databricks' recommendation for production* |

The governing principle from the docs: **start with the most managed layer** and drop down only when your requirements exceed it.

## Two defaults that catch people out

**1. `inferColumnTypes` has opposite defaults depending on the surface.**

| Surface | Option | Default |
|---|---|---|
| A, D (`cloudFiles`) | `cloudFiles.inferColumnTypes` | **`false`** — JSON/CSV/XML columns arrive as STRING |
| B, C (`read_files`) | `inferColumnTypes` | **`true`** |

Every script here sets it explicitly rather than relying on the default.

**2. The default evolution mode fails the stream on purpose.**

`addNewColumns` (the default when no schema is supplied) adds the column, then throws `UnknownFieldException` and expects a restart. That's not a bug — it's the handoff mechanism. `e_schema_evolution_demo.py` makes it happen so you can see it.

## Running the sequence

```
generator wave=reset      →  clean slate
generator wave=1          →  10 clean rows
   run any surface        →  10 rows
   run it AGAIN           →  still 10 rows   ← exactly-once, tracked by file path
generator wave=2          →  +10 rows, 2 malformed
   run any surface        →  20 rows, 2 in _rescued_data
generator wave=3          →  +5 rows with a NEW COLUMN
   run surface A or E     →  FAILS with UnknownFieldException
   run it again           →  25 rows, promo_code now present
```

## File discovery: what this lab uses vs. what production wants

These scripts use **directory listing** — it needs only storage read access, so it works everywhere without extra IAM setup.

For production, Databricks recommends **file notification mode** instead, because directory listing continuously lists the whole directory and can significantly increase `LIST` API costs. On AWS that means **SNS** (notification) + **SQS** (queue), limit 100 per bucket. It's shown commented in `a_pyspark_cloudfiles.py`.

Neither mode guarantees the order in which files are discovered.

## Checkpoints

Checkpoint and schema locations deliberately live in a **separate volume** (`checkpoints`) from the data. Auto Loader state must never sit anywhere a cloud lifecycle policy could delete it — losing the checkpoint means losing exactly-once tracking and reprocessing everything.

Changing the checkpoint location means you have **abandoned the previous stream and started a new one**.

## Study notes

- [`../../../../de-associate/02-ingestion/02-auto-loader.md`](../../../../de-associate/02-ingestion/02-auto-loader.md) — engine, checkpoints, options
- [`../../../../de-associate/02-ingestion/03-schema-evolution.md`](../../../../de-associate/02-ingestion/03-schema-evolution.md) — the five modes, `_rescued_data`
- [`../../../../de-associate/02-ingestion/04-file-detection-modes.md`](../../../../de-associate/02-ingestion/04-file-detection-modes.md) — listing vs. notification
- [`../../../../de-associate/02-ingestion/06-streaming-tables.md`](../../../../de-associate/02-ingestion/06-streaming-tables.md) — `read_files`, streaming tables

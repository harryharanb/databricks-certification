# 2.6 — `read_files` & Streaming Tables

> **Objectives:** ingestion patterns · `COPY INTO` alternatives · Auto Loader in SQL.

This is **the modern SQL ingestion path** — and Databricks' current recommendation over `COPY INTO`.

---

## `read_files` — the table-valued function

> "Reads files under a provided location and returns the data in **tabular form**."

- **Formats:** JSON, CSV, XML, TEXT, BINARYFILE, PARQUET, AVRO, ORC
- **Automatic format detection** and **unified schema inference**
- Paths: ADLS, S3, GCS — with **glob pattern support**

### Syntax

```sql
read_files(path [, option_key => option_value ] [...])
```

⚠️ Options must use **named parameter invocation** (`=>`), not positional.

### Key options

| Option | Default | Purpose |
|---|---|---|
| `format` | auto-inferred | File type |
| `schema` | — | DDL-formatted schema string; omitted → unified inference |
| ⚠️ `inferColumnTypes` | **`true`** | Infer exact types |
| `partitionColumns` | — | Hive-style partition columns |
| `schemaHints` | — | Override specific inferred elements |
| `useStrictGlobber` | `true` | Strict glob matching |
| `maxBytesPerTrigger` | — | Byte limit per trigger (e.g. `10g`) |
| `maxFilesPerTrigger` | **1000** | File count per trigger |
| `schemaEvolutionMode` | — | Same modes as Auto Loader |
| `includeExistingFiles` | **`true`** | Process files already present |

> ⚠️ **Careful:** `read_files` defaults `inferColumnTypes` to **`true`**, while the Auto Loader `cloudFiles.inferColumnTypes` option defaults to **`false`**. Different defaults for the same idea — an easy trap.

### Schema inference

Without an explicit schema, `read_files` "attempts to **infer a unified schema across the discovered files**." For **Hive-partitioned** directories (`/column_name=column_value/`), partition columns are **automatically detected** and added to the inferred schema.

### The `_metadata` column

Provides file-level info — accessible **only through explicit selection**:

`file_path` · `file_name` · `file_size` · `file_modification_time` · `file_block_start` · `file_block_length`

---

## Examples

**Batch read with auto-detection:**
```sql
SELECT * FROM read_files('s3://bucket/path');
```

**CSV with an explicit schema:**
```sql
SELECT * FROM read_files('s3://bucket/path',
  format => 'csv',
  schema => 'id int, ts timestamp, event string');
```

**Unstructured files (binary):**
```sql
SELECT * EXCEPT (content), _metadata
FROM read_files('/Volumes/catalog/schema/volume', format => 'binaryFile');
```

---

## Streaming tables

> A standalone streaming table is "a table registered to **Unity Catalog** with extra support for **streaming or incremental data processing**, defined **outside of a Lakeflow pipeline**."

### Syntax

```sql
CREATE OR REFRESH STREAMING TABLE table_name
SCHEDULE EVERY <interval>
AS SELECT * FROM STREAM <source>;
```

⭐ **The `STREAM` keyword is required** to get streaming semantics when reading from the source.

**Example:**
```sql
CREATE OR REFRESH STREAMING TABLE sales
SCHEDULE EVERY 1 hour
AS SELECT product, price FROM STREAM raw_data;
```

### Ingesting files — `STREAM read_files(...)`

```sql
CREATE OR REFRESH STREAMING TABLE sales
SCHEDULE EVERY 1 hour
AS SELECT * FROM STREAM read_files(
  '/path/to/files',
  format => 'json'
);
```

> ⭐ In this context `read_files` **"leverages Auto Loader"** for incremental file processing and supports schema evolution as new data arrives.
>
> **This is how you use Auto Loader from pure SQL.**

Use `includeExistingFiles => false` to process **only newly arrived** data:

```sql
CREATE OR REFRESH STREAMING TABLE avro_data
AS SELECT * FROM STREAM read_files('gs://bucket/data',
  includeExistingFiles => false);
```

---

## How streaming tables run

- ⭐ **"A pipeline is automatically created for each streaming table."**
- These pipelines are **serverless** and handle refresh operations
- ⭐ They **don't consume SQL warehouse compute** — the warehouse **only monitors** updates

---

## Refresh behavior ⭐

> "A streaming table refresh **only evaluates new rows that have arrived after the last update**, and **appends only the new data**."

| | Behavior |
|---|---|
| **Normal refresh** | **Incremental** — new rows only |
| **Changing the definition** | ⚠️ Does **not** recalculate existing data. Removing a filter won't reprocess previously filtered rows. |
| **Full refresh** | `REFRESH STREAMING TABLE sales FULL;` — recomputes **all** source data |

> **Exam trap:** "the team changed the query but old rows still look wrong" → they need a **`FULL` refresh**.

---

## When to use streaming tables

- Incremental loading from **Kafka and cloud storage**
- **Automatic, scheduled processing** with managed refresh cycles
- ⭐ **Databricks' recommended SQL ingestion path**, over `COPY INTO`

---

## 🔑 Remember

- `read_files` = **table-valued function** reading files into tabular form; **named parameters (`=>`) required**
- Supports **automatic format detection** and **unified schema inference**; auto-detects **Hive partition columns**
- ⚠️ `read_files` **`inferColumnTypes` defaults to `true`** — opposite of Auto Loader's `cloudFiles.inferColumnTypes` (`false`)
- **`_metadata`** column (file_path, file_name, file_size, file_modification_time…) must be **explicitly selected**
- ⭐ **`CREATE OR REFRESH STREAMING TABLE … AS SELECT … FROM STREAM read_files(...)`** — the **`STREAM` keyword is mandatory**
- ⭐ **`STREAM read_files(...)` leverages Auto Loader** — this is Auto Loader from SQL
- ⭐ **A pipeline is automatically created per streaming table**, runs **serverless**, and does **not** use SQL warehouse compute
- **Refresh is incremental** — only new rows, appended
- ⭐ **Definition changes don't reprocess old data** → use **`REFRESH STREAMING TABLE … FULL`**
- **`includeExistingFiles => false`** ingests only newly arrived files
- **Streaming tables are the recommended SQL ingestion path over `COPY INTO`**

---

## Going deeper

> 📎 **What actually *starts* a refresh** (why directory listing is not a trigger),
> the full **`SCHEDULE` / `ALTER STREAMING TABLE`** surface, `CREATE FLOW` and
> **`AUTO CDC`**, backfilling history from a different path with a **`ONCE` flow**,
> what **ad-hoc `INSERT`/`COPY INTO`** can and can't do, and how to **reset a table**
> without losing data →
> [`../../deep-dives/04-streaming-tables.md`](../../deep-dives/04-streaming-tables.md)
>
> **The read/write API side** — why there's no `spark.write`, `mode()` vs
> `outputMode()`, and why `cloudFiles` is a source and never a sink →
> [`../../deep-dives/03-read-write-apis-and-merge-targets.md`](../../deep-dives/03-read-write-apis-and-merge-targets.md)
>
> Not required for the exam — the exam-relevant facts are all above.

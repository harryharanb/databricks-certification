# 🔁 Domain 2 — Pre-Exam Cheat Sheet

**21% · ~9 questions.** Read this in the last 5 minutes before the exam.

---

## Numbers to memorize ⭐

| Fact | Value |
|---|---|
| Auto Loader schema inference sample | **first 50 GB or 1000 files**, whichever first |
| `cloudFiles.maxFilesPerTrigger` default | **1000** (hard limit) |
| `cloudFiles.maxBytesPerTrigger` | **soft limit** (can be exceeded) |
| `cloudFiles.inferColumnTypes` default | **`false`** |
| `read_files` `inferColumnTypes` default | ⚠️ **`true`** (opposite!) |
| `read_files` `maxFilesPerTrigger` default | **1000** |
| `includeExistingFiles` default | **`true`** |
| `allowOverwrites` default | **`false`** (⇒ exactly-once) |
| UI upload limits | **10 files, under 2 GB total** |
| CDC staging storage retention | **30 days** |
| `maxFileAge` | min **14 days**, recommended **90 days** |
| File events: run stream at least every | **7 days** |
| S3 / GCS notification limit | **100 per bucket** |
| Azure notification limit | **500 per account** |
| S3 list page size | **1,000** (ADLS 5,000 · GCS 1,024) |
| `numPartitions` (JDBC) | **keep ≤ 50** |
| Oracle default `fetchSize` | **10** |
| `VARIANT` available from | **DBR 15.3+** |

---

## Auto Loader

- **Structured Streaming source `cloudFiles`**; processes **new files incrementally**
- State = **checkpoint with a RocksDB key-value store** → ⭐ **exactly-once**, tracked **by file path**
- ⭐ **Changing the checkpoint = new stream = full reprocess**
- Never checkpoint where a **lifecycle policy** can delete files
- Three essentials: **`cloudFiles.format`** + **`cloudFiles.schemaLocation`** + **`checkpointLocation`**
- Scales to **millions of files/hour**; sources include **UC volumes**
- Formats: JSON, CSV, XML, PARQUET, AVRO, ORC, TEXT, BINARYFILE
- ⭐ **`Trigger.AvailableNow` = batch mode** (the objective's "batch modes")
- Production: run **inside Lakeflow pipelines**; monitor **`numFilesOutstanding`**

## Schema inference & evolution ⭐⭐

- **`cloudFiles.schemaLocation` enables BOTH inference and evolution**; schema kept in a **`_schemas` dir**
- Samples **50 GB / 1000 files**; **untyped formats (JSON/CSV/XML) → STRING**
- **Empty source dir ⇒ must provide a schema**

| Mode | Behavior |
|---|---|
| ⭐ **`addNewColumns`** (default, no schema given) | Adds columns, **FAILS with `UnknownFieldException`**, **restart resumes** |
| `addNewColumnsWithTypeWidening` | Adds + **widens types** (int→long) |
| `rescue` | **Never evolves**; all new → rescued column |
| `failOnNewColumns` | **Permanent failure**, manual fix |
| `none` | **Ignores** new columns *(default when a schema IS provided)* |

- ⭐ **`_rescued_data`** = **missing columns · type mismatches · case mismatches**, stored as JSON with the **source file path**
- **`schemaHints`** override types without a full schema; works on **structs, arrays, maps**

## File detection modes ⭐

| | Directory listing | File notification |
|---|---|---|
| Finds files by | **Listing the directory** | **Cloud events** |
| Setup / permissions | ⭐ **Minimal** | Higher |
| Cost at scale | ⚠️ **High LIST costs** | ⭐ **Lower** |
| Scale | Limited | ⭐ **Millions/hour** |
| Ordering | ❌ none | ❌ none |

- ⭐ **Databricks recommends file notification for most workloads**
- ⭐ **AWS = SNS + SQS** · GCS = **Pub/Sub** (both) · Azure = **Event Grid + Queue Storage**
- ⭐ **File events (recommended) = one Databricks-managed queue per external location**; classic = one per stream
- Falls back to **directory listing** if the cache expires from infrequent runs
- **`backfillInterval`** covers missed cloud events
- **Incremental listing is deprecated**

## `COPY INTO`

- **SQL**, loads files → **Delta table**; ⭐ **exactly-once / idempotent by default** (already-loaded files **skipped**)
- **`FORMAT_OPTIONS` = parsing** · **`COPY_OPTIONS` = copy behavior**
- `mergeSchema` in **both** clauses · `multiLine` for multi-line JSON
- ⭐ **`force = 'true'` overrides idempotency**
- Scale: **thousands of files** (Auto Loader = millions)
- ⭐ **Databricks now recommends streaming tables over `COPY INTO`** for SQL users

## `read_files` & streaming tables

- **Named parameters (`=>`) required**; auto format detection; auto-detects **Hive partition columns**
- **`_metadata`** column must be **explicitly selected**
- ⭐ **`CREATE OR REFRESH STREAMING TABLE … AS SELECT … FROM STREAM read_files(...)`** — **`STREAM` keyword mandatory**
- ⭐ **`STREAM read_files(...)` leverages Auto Loader** = Auto Loader from SQL
- ⭐ **A pipeline is auto-created per streaming table**, runs **serverless**, does **not** use SQL warehouse compute
- **Refresh is incremental**; ⭐ **definition changes don't reprocess old data → `REFRESH STREAMING TABLE … FULL`**
- **`includeExistingFiles => false`** = only new files

## Lakeflow Connect ⭐

Managed connectors handle: **auth · CDC · edge cases · API maintenance · retries · schema evolution**

**CDC databases (4): MySQL · PostgreSQL · SQL Server · Oracle**

```
Connection (UC object) → Ingestion Gateway (CLASSIC, continuous)
  → Staging (UC volume, 30-day purge) → Ingestion Pipeline (SERVERLESS)
  → Destination = STREAMING TABLES
```

- ⭐ **Gateway = classic compute** (must beat change-log truncation) · **Pipeline = serverless**
- **SaaS connectors: 3 components, NO gateway, fully serverless**; 31+ sources
- **Managed = Databricks-supported** · **Community = community-maintained**
- Connections are **UC securable objects**; destinations are **always streaming tables**

## JDBC / REST

- ⭐⭐ **Three ways to reach an external DB: bundled connectors · UC JDBC connection · raw inline JDBC**
- ⭐⭐ **Serverless CAN query external databases** (bundled connectors or a **UC JDBC connection**). ⚠️ Only **inline `url`/`user`/`password`** is blocked — "must use UC for external data sources" = **UC-governed credentials**, not "no JDBC"
- ⭐ Bundled: **PostgreSQL · SQL Server · MySQL/MariaDB · Snowflake · Redshift · BigQuery · Azure Synapse · HTTP**; **serverless writes** for **PostgreSQL, SQL Server, MySQL, Snowflake, Redshift**
- ⭐ **UC JDBC connection**: `CREATE CONNECTION … TYPE JDBC`, **driver JAR in a UC volume**, query with **`.option("databricks.connection", …)`** or **`remote_query()`**
- ⭐ Works on **serverless · standard/dedicated (DBR 17.3 LTS+) · SQL warehouses (Pro/serverless 2025.35+)**
- ⭐ UC JDBC: **append/overwrite whole tables only, no row-level DML**; **400 MiB driver memory**; **DB and workspace can't share a VPC**
- ⚠️ **UC JDBC connection ≠ Lakehouse Federation** (foreign catalogs are incompatible, and LF is off the exam)
- Store credentials in **secrets**, not the URL (a UC connection is better still)
- ⚠️ **Custom third-party Spark JARs → dedicated clusters only**
- Parallelism: **`partitionColumn` + `lowerBound`/`upperBound` + `numPartitions`**
- ⭐ **`numPartitions` ≤ 50**, use an **indexed** partition column
- **`fetchSize`**: too low → round trips, too high → OOM
- **Pushdown** = subquery in `dbtable`
- REST pattern: **land raw JSON to a volume → Auto Loader → Lakeflow Job schedule**

## Semi-structured

- ⭐ **`VARIANT` (DBR 15.3+) recommended for most JSON**
- **Structs = best read perf**, ⭐ **only option with stats + data skipping**
- ❌ **No statistics on maps/arrays or inside JSON strings**
- **JSON strings = worst read** (full parse per query); query with **`:` operator**
- ⭐ **Extract frequently filtered fields into real columns** — stats/partitioning/clustering don't reach inside JSON or maps
- Unstructured → **`BINARYFILE`**

---

## Choosing an ingestion method ⭐⭐

> **Start with the most managed layer; drop down only if requirements exceed it.**
> **Managed connectors → Lakeflow pipelines → Structured Streaming**

| Scenario says… | Answer |
|---|---|
| "millions of files" / "scales" / "as they arrive" | **Auto Loader** |
| "SQL users" + "scalable and robust" | **Streaming table** (`STREAM read_files`) |
| "simple" / "idempotent" / "skip already loaded" | **`COPY INTO`** |
| "LIST API costs high" | **File notification mode** |
| "minimal setup / limited permissions" | **Directory listing mode** |
| Salesforce, Workday, ServiceNow, Jira | **Managed SaaS connector** |
| MySQL/Postgres/SQL Server/Oracle + changes | **Managed database connector (CDC)** |
| Kafka / Kinesis / Pub/Sub | **Standard streaming connector** |
| REST API | **Notebook + Lakeflow Job** |
| "schema changes over time" | **Auto Loader schema evolution** |
| "don't lose malformed records" | **`_rescued_data`** |
| "scheduled batch, incremental" | ⭐ **`Trigger.AvailableNow`** |
| No connector exists | **Drop a layer** |

⚠️ **Delta Sharing and Lakehouse Federation are REMOVED from the exam.**
⚠️ On **serverless**: `AvailableNow` ✓ · `ProcessingTime` ✗ · `Continuous` ✗

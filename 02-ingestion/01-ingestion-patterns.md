# 2.1 — Ingestion Patterns & the ETL Stack

> **Objective:** Enable and detail data ingestion patterns, including **batch, streaming, and incremental loading**, and import data from sources such as **local files, Lakeflow Connect standard connectors, and Lakeflow Connect managed connectors**.

---

## The three ingestion patterns

| Pattern | What it means | Typical tools |
|---|---|---|
| **Batch** | Load a bounded set of data on a schedule; reprocesses the defined set | `COPY INTO`, scheduled jobs, JDBC reads |
| **Streaming** | Continuously process records as they arrive | Structured Streaming, Kafka/Kinesis sources, streaming tables |
| **Incremental** | Process **only what's new** since the last run — the middle ground | **Auto Loader**, `COPY INTO` (idempotent), streaming tables, CDC connectors |

> ⭐ **Incremental is the pattern Databricks pushes.** Auto Loader with `Trigger.AvailableNow` gives you *batch scheduling with incremental semantics* — this is exactly what the objective means by "**Auto Loader … in batch modes**."

---

## Layers of the ETL stack ⭐

Databricks organizes ingestion from **most customizable** to **most managed**:

```
┌──────────────────────────────────────────────────┐
│ MANAGED CONNECTORS            most automated     │
│  source-specific auth, CDC, edge case handling,  │
│  long-term API maintenance, automated retries,   │
│  automated schema evolution                      │
├──────────────────────────────────────────────────┤
│ LAKEFLOW PIPELINES            moderate           │
│  declarative framework — orchestration,          │
│  monitoring, data quality handled automatically  │
├──────────────────────────────────────────────────┤
│ STRUCTURED STREAMING          most customizable  │
│  end-to-end fault tolerance, exactly-once        │
│  guarantees, full Spark API flexibility          │
└──────────────────────────────────────────────────┘
```

### ⭐ The governing recommendation

> Databricks **"recommends starting with the most managed layer"** and moving to lower-level tools **only if** requirements exceed the available functionality.

This single principle answers a lot of "which approach should the engineer use?" questions: **default to the most managed option that meets the requirements.**

---

## Standard vs. managed connectors

| | **Standard connectors** | **Managed connectors** |
|---|---|---|
| What | Sources you wire up yourself with Spark/pipelines | Fully managed, Databricks-maintained connectors |
| Customization | **Higher** — "higher levels of ingestion pipeline customization compared to the managed connectors" | Lower, but far less to build |
| Handles for you | You handle it | **Auth, incremental reads, CDC, schema evolution, retries, API maintenance** |
| Compute | Your choice | **Serverless** (ingestion pipeline) |
| Governance | Unity Catalog | Unity Catalog |
| Sources | Cloud object storage, SFTP, Kafka, Kinesis, Pub/Sub | Databases, SaaS apps, file sources, streaming |

### Standard connector sources

| Source | Available via |
|---|---|
| **Cloud object storage** | **Auto Loader** — Structured Streaming, Lakeflow pipelines, or Databricks SQL |
| **SFTP servers** | File ingestion connector (Python, SQL) |
| **Apache Kafka** | Structured Streaming source, Lakeflow pipelines, or Databricks SQL |
| **Amazon Kinesis** | Structured Streaming source, Lakeflow pipelines, or Databricks SQL |
| **Google Pub/Sub** | Structured Streaming source |

> Managed connectors are covered in `07-lakeflow-connect.md`.

---

## Loading local files

Path: **New > Add or upload data > Create or modify a table**

| Constraint | Value |
|---|---|
| **Supported types** | CSV, TSV, JSON, Avro, Parquet, text (`.csv`, `.tsv`, `.tab`, `.json`, `.avro`, `.parquet`, `.txt`) |
| ⭐ **Max files per upload** | **10 files at a time** |
| ⭐ **Max total size** | **Under 2 GB** |
| **Compressed files** | ❌ zip / tar **not supported** |
| **Requires** | Access to running compute + schema permissions |
| **Supported compute** | SQL warehouses, serverless, dedicated — ⚠️ **group clusters not supported** |
| **Storage** | "Uploaded to a secure internal location within your account which is **garbage collected daily**" |

Other UI paths: the **Add Data UI** (load from cloud object storage) and **`COPY INTO`**.

---

## 🔑 Remember

- Three patterns: **batch · streaming · incremental**
- **Incremental = only what's new**; Auto Loader and `COPY INTO` are both incremental
- ETL stack layers, most managed → most custom: **Managed connectors → Lakeflow pipelines → Structured Streaming**
- ⭐ **"Start with the most managed layer"** and drop down only when requirements demand it
- **Standard connectors = more customization**; **managed connectors = auth + CDC + schema evolution + retries handled for you**
- Standard connector sources: **cloud object storage (Auto Loader), SFTP, Kafka, Kinesis, Pub/Sub**
- Managed connector pipelines run on **serverless**
- Local file upload: **10 files max, under 2 GB total, no zip/tar**, garbage collected daily
- Structured Streaming = **end-to-end fault tolerance with exactly-once guarantees**

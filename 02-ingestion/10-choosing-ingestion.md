# 2.10 — Choosing an Ingestion Method ⭐⭐

> **Objective:** **Prioritize between** Auto Loader, Lakeflow Connect (standard and managed connectors), partner connectors, and other ingestion methods based on technical requirements such as **data volume, ingestion frequency, data types, and governance needs with Unity Catalog**.

This is an explicit "prioritize between" objective — expect scenario questions. **This is the file to reread.**

---

## The governing principle ⭐

> Databricks **"recommends starting with the most managed layer"** and moving to lower-level tools **only if requirements exceed the available functionality.**

```
   START HERE
        ↓
┌───────────────────────┐
│ MANAGED CONNECTORS    │  Is there a connector for this source?
└───────────┬───────────┘  YES → use it. Done.
            │ NO
            ▼
┌───────────────────────┐
│ LAKEFLOW PIPELINES    │  Declarative — orchestration, monitoring,
│ (+ Auto Loader)       │  data quality handled for you
└───────────┬───────────┘
            │ needs exceed this
            ▼
┌───────────────────────┐
│ STRUCTURED STREAMING  │  Full Spark API control
└───────────────────────┘
```

---

## Decision by source type

| Source | Method |
|---|---|
| **Cloud object storage** (S3/ADLS/GCS/volumes) | ⭐ **Auto Loader** (Python) or **`STREAM read_files`** in a streaming table (SQL) |
| **Cloud storage, simple modest-volume SQL load** | **`COPY INTO`** |
| **MySQL / PostgreSQL / SQL Server / Oracle** | ⭐ **Lakeflow Connect database connector (CDC)** |
| **Salesforce, Workday, ServiceNow, Jira, Google Ads…** | ⭐ **Lakeflow Connect SaaS connector** |
| **Google Drive, SharePoint** | **Lakeflow Connect file source connector** |
| **Kafka / Kinesis / Pub/Sub** | **Standard connector** — Structured Streaming or Lakeflow pipelines |
| **SFTP server** | **File ingestion connector** (standard) |
| **Arbitrary REST API** | **Notebook + REST client → land to volume → Auto Loader**, scheduled with Lakeflow Jobs |
| **Database with no managed connector** | **JDBC in a notebook**, scheduled with Lakeflow Jobs — via a **bundled connector** or a **UC JDBC connection** (both work on serverless; inline credentials don't) |
| **Local files, one-off** | **Add data UI** (≤10 files, <2 GB) |

---

## Decision by the four stated criteria

The objective names four criteria explicitly. Map each:

### 1. Data volume

| Volume | Method |
|---|---|
| A few files, one-off | **UI upload** (10 files, 2 GB max) |
| **Thousands of files** | **`COPY INTO`** |
| ⭐ **Millions / billions of files** | **Auto Loader** |
| Millions of files **per hour** | **Auto Loader + file notification mode** |

### 2. Ingestion frequency

| Frequency | Method |
|---|---|
| One-off / manual | UI upload, `COPY INTO` |
| **Scheduled batch** | ⭐ **Auto Loader with `Trigger.AvailableNow`**, or a streaming table with `SCHEDULE EVERY` |
| **Continuous / near-real-time** | **Structured Streaming** with `Trigger.ProcessingTime`, or a streaming connector |
| Continuous **but on serverless** | ⚠️ **`AvailableNow` only** — `ProcessingTime` unsupported on serverless |

### 3. Data types

| Type | Method |
|---|---|
| Structured files (Parquet, Avro, ORC) | Auto Loader / `read_files` — schemas merge cleanly |
| **Semi-structured (JSON, nested)** | Auto Loader + **`_rescued_data`**; store as **`VARIANT`** or structs |
| **Unstructured (docs, images)** | **`BINARYFILE`** format |
| **Change data from a database** | **CDC connector** |

### 4. Governance needs (Unity Catalog)

- **Every** modern path lands in **Unity Catalog–governed tables** — that's in the wording of nearly every objective
- **Managed connectors** are UC-governed by construction; **connections are UC securable objects**
- ⚠️ **Serverless requires Unity Catalog** — a non-UC workspace can't use serverless ingestion pipelines
- Destination for managed connectors is always a **streaming table**

---

## Head-to-head comparisons

### `COPY INTO` vs. Auto Loader ⭐

| | `COPY INTO` | Auto Loader |
|---|---|---|
| Interface | **SQL only** | Python + SQL |
| Scale | **Thousands of files** | ⭐ **Millions+** |
| State | Tracked in target table | **RocksDB checkpoint** |
| Schema evolution | `mergeSchema` | **5 modes + rescued data** |
| Discovery | Lists source | **Listing or notification** |
| Idempotent | ✅ | ✅ |

### `COPY INTO` vs. streaming tables ⭐

> "For a more scalable and robust file ingestion experience, Databricks recommends that **SQL users use streaming tables**."

**Scale/robustness/production mentioned → streaming table. Simple idempotent SQL load → `COPY INTO`.**

### Standard vs. managed connectors

| | Standard | Managed |
|---|---|---|
| Customization | ⭐ **Higher** | Lower |
| Auth, CDC, retries, schema evolution | **You build it** | ⭐ **Handled** |
| Compute | Your choice | **Serverless** (pipeline) |
| Pick when | Requirements exceed managed functionality | ⭐ **A connector exists — default here** |

### Managed vs. community vs. partner connectors

- **Managed** — built and **fully supported by Databricks**
- **Community** — built and maintained by the **community**
- **Partner** — third-party tools via Partner Connect
- ⭐ Prefer **managed** when one exists

---

## Keyword → answer reflexes

| Scenario says… | Answer |
|---|---|
| "millions of files", "billions", "scales" | **Auto Loader** |
| "new files as they arrive", "incrementally" | **Auto Loader** |
| "SQL users", "scalable and robust" | **Streaming table** (`STREAM read_files`) |
| "simple", "idempotent", "already-loaded files skipped" | **`COPY INTO`** |
| "LIST API costs are high" | **File notification mode** |
| "minimal setup / limited cloud permissions" | **Directory listing mode** |
| "Salesforce / Workday / ServiceNow / Jira" | **Managed SaaS connector** |
| "MySQL / Postgres / SQL Server / Oracle" + "changes" | **Managed database connector (CDC)** |
| "Kafka / Kinesis / Pub/Sub" | **Standard streaming connector** |
| "REST API" | **Notebook + Lakeflow Job** |
| "schema changes over time" | **Auto Loader schema evolution** |
| "don't lose malformed records" | **`_rescued_data`** |
| "scheduled batch, but incremental" | ⭐ **`Trigger.AvailableNow`** |
| "no connector exists for this source" | **Drop one layer: Lakeflow pipelines, then Structured Streaming** |

---

## ⚠️ Removed from the exam

**Delta Sharing** and **Lakehouse Federation** were **removed** in the May 2026 revision. If older practice material presents Lakehouse Federation as the answer for "query an external database," that's **out of scope now** — the in-scope answers are **managed database connectors (CDC)** or **JDBC in a notebook**.

---

## 🔑 Remember

- ⭐ **Start with the most managed layer**; drop down only when requirements exceed it
- **Managed connectors → Lakeflow pipelines → Structured Streaming** (managed → custom)
- **Auto Loader** for cloud storage at scale · **`COPY INTO`** for simple SQL loads · **streaming tables** for scalable SQL
- **CDC connectors** for the four databases · **SaaS connectors** for enterprise apps
- **File notification** when LIST costs matter; **directory listing** when permissions are limited
- ⭐ **`Trigger.AvailableNow`** = scheduled batch with incremental semantics
- Everything lands in **Unity Catalog–governed tables**; **serverless requires UC**
- **Delta Sharing and Lakehouse Federation are off the exam**

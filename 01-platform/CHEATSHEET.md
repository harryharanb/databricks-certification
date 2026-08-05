# 🔁 Domain 1 — Pre-Exam Cheat Sheet

**Read this in the last 5 minutes before the exam. Nothing else.**

---

## Renames — know both names

| Old | New |
|---|---|
| Shared access mode / **High Concurrency** | **Standard** |
| Single user access mode | **Dedicated** |
| Databricks Repos | **Git Folders** |
| Databricks Asset Bundles | **Declarative Automation Bundles** |
| Delta Live Tables (DLT) | **Lakeflow Spark Declarative Pipelines** |
| Workflows | **Lakeflow Jobs** |

---

## Numbers & dates to memorize

| Fact | Value |
|---|---|
| Serverless SQL warehouse startup | **2–6 seconds** |
| Pro / Classic SQL warehouse startup | **~4 minutes** |
| Photon enabled by default from | **DBR 9.1 LTS+** |
| Scala on **Standard** access mode requires | **DBR 13.3 LTS+ *and* Unity Catalog** |
| "Auto" access mode picks **Dedicated** when | **ML runtime · GPU · DBR < 14.3** |
| Fine-grained access control on **Dedicated** | **DBR 15.4 LTS+ + serverless enabled** |
| Unity Catalog auto-enabled for workspaces created after | **November 8, 2023** |
| Serverless job max runtime | **7 days** |
| Serverless UDF memory cap | **1 GB** |
| Serverless `createDataFrame` row cap | **128 MB** |
| `system.billing.usage` delay | **up to 24 hours** |
| Photon benefit negligible below | **2-second** queries |

---

## Architecture

- **Control plane** = Databricks account — web app, notebooks UI, scheduler, cluster manager, metadata
- **Compute plane** = **where data is processed**
- **Serverless compute plane → Databricks account** (same region as workspace)
- **Classic compute plane → YOUR AWS account**, in the workspace VPC
- **Account** = identity, workspace admin, **metastore governance, billing**, across regions
- Workspace storage bucket = **system data + UC workspace catalog + legacy DBFS** → **never delete/modify**
- Lakehouse pillars: **Spark + Delta Lake + Unity Catalog**
- **Bronze = raw & single source of truth** · **Silver = validated/deduped** · **Gold = aggregated, fewest datasets**

## Delta Lake

- **Parquet + transaction log**; the **default format for every table**
- **Each commit increments the table version**
- **Failed transaction → untracked files → cleaned by VACUUM** (never corrupts the table)
- **OPTIMIZE compacts** · **VACUUM deletes obsolete files**
- **Liquid clustering replaces partitioning**
- **Schema enforcement = validate on write** · **evolution = change structure without rewriting**
- **Optimistic concurrency, no locks → no deadlocks**
- Write stages: **Read → Write → Validate & commit**; **append-only skips Read**
- ⭐ **Snapshot isolation on reads · write-serializable isolation on writes**
- One SQL statement = one transaction; group with **`BEGIN ATOMIC … END;`**

## Unity Catalog

- Governs **data AND AI**
- **metastore → catalog → schema → object**; namespace = **`catalog.schema.object`**
- **Metastore** holds **storage credentials, external locations, connections, shares**
- Objects: **tables · volumes · views · functions · models · services**
- **Managed = governance + storage** · **External = governance only**
- Privileges → **users, service principals, groups**; **inherit downward**
- Auditing via **system tables**

---

## Compute

| Classic type | Note |
|---|---|
| **All-purpose** | Interactive; persists; **highest DBU rate** |
| **Jobs compute** | Ephemeral, dies with the job; **cheaper DBU rate** |
| **Lakeflow pipelines** | Runs declarative pipelines |

| Access mode | Key fact |
|---|---|
| **Standard** | Multi-user, **Lakeguard**-isolated. **Python/SQL ✓ · Scala (13.3 LTS+ & UC) ✓ · R ✗** |
| **Dedicated** | One user/group. **RDD · GPU · R · privileged access** |

- **Lakeguard** = **Spark Connect decoupling + container sandboxing + UDF sandboxing**
- Permissions: **NO PERMISSIONS < CAN ATTACH TO < CAN RESTART < CAN MANAGE**

### SQL warehouses ⭐

| | Serverless | Pro | Classic |
|---|---|---|---|
| Photon | ✓ | ✓ | ✓ |
| **Predictive I/O** | ✓ | ✓ | ✗ |
| **Intelligent Workload Mgmt** | ✓ | ✗ | ✗ |
| Startup | **2–6 s** | ~4 min | ~4 min |
| Runs in | Databricks acct | Your acct | Your acct |

### Config

- **Driver defaults to the same instance type as workers**; holds **notebook state + SparkContext** → size up for `collect()`
- **Spark needs ≥1 worker**; **0 workers = non-Spark only**
- **Single node**: driver = master + worker; **can't scale to 0, can't convert to multi-node**
- Autoscaling: **Premium = optimized**, **Standard plan = standard**
- ⭐ **Driver is ALWAYS on-demand**, even with spot workers
- Runtime: **current** for all-purpose, **LTS for production jobs**, **ML runtime** for DS
- **Policies limit options**; default **Personal Compute**; **not on serverless**

### Photon

- **Vectorized C++ engine, columnar batches**; no code changes
- ❌ **UDFs · RDD APIs · Dataset APIs · stateful streaming** → **falls back to Spark**
- **Changes the DBU rate**; useless under **2 s**

### Pools

- **Reduce cluster start + autoscaling time**
- ⭐ **No DBUs while idle — BUT the cloud provider still bills the VMs**
- **Not supported on serverless**

---

## Serverless CANNOT

```
R · Scala (notebooks) · RDD APIs · Spark UI · Spark logs
init scripts · instance pools · compute policies · env vars
most Spark configs · compute-scoped libraries · Maven
caching (cache/persist/checkpoint/cacheTable) · global temp views
Hive SerDe · JARs in notebooks · Container Services
```

- **Unity Catalog required** · **DBFS limited** → use **UC volumes / workspace files**
- **ANSI SQL on by default**
- **UDFs: no internet, 1 GB cap**
- ⭐⭐ **But serverless CAN query external databases** — via **bundled connectors** (PostgreSQL, SQL Server, MySQL, Snowflake, Redshift, BigQuery, Synapse, HTTP) or a **UC JDBC connection**. ⚠️ Only **inline `url`/`user`/`password`** is blocked
- Streaming: **`AvailableNow` ✓ · `Once` ✓(deprecated) · `ProcessingTime` ✗ · `Continuous` ✗**

---

## Cost

- **Classic = two bills** (DBUs + your AWS infra) · **Serverless = one bill**
- **Jobs compute cheaper than all-purpose**
- **Auto-termination** = biggest waste-cutter
- **Tags attribute cost, don't reduce it**
- **`system.billing.usage`**, ≤24 h delay

---

## Decision reflexes

| Scenario says… | Answer |
|---|---|
| Many analysts, ad hoc SQL, fast start, concurrency, cost control | **Serverless SQL warehouse** *(legacy phrasing: high-concurrency cluster + autoscaling)* |
| Scheduled / automated ETL | **Jobs compute** |
| Interactive dev & collaboration | **All-purpose, Standard mode**, auto-terminate |
| **R / RDD / GPU / privileged access** | **Dedicated** |
| **init script / pool / Spark UI / Spark config / caching** | **NOT serverless → classic** |
| Frequent short clusters, slow starts | **Pools** |
| Small data, single-machine ML | **Single node** |
| Cost-sensitive fault-tolerant batch | **Spot workers** (driver on-demand) |
| No serverless in region / custom networking | **Pro SQL warehouse** |
| Sub-second, high concurrency, SELECT only | **Lakehouse Real-Time (Beta)** |
| Rollbacks + audit + single source of truth for BI & AI | **Delta Lake ACID + time travel + Unity Catalog** |
| Driver OOM on `collect()` | **Bigger driver node** |

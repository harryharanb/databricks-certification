# 1.5 — Compute Types

> **Objective:** Understand the platform's compute services, including their characteristics, limitations, and cost models.
>
> Sources: [Compute](https://docs.databricks.com/aws/en/compute/) · [Classic compute](https://docs.databricks.com/aws/en/compute/use-compute) · [Serverless](https://docs.databricks.com/aws/en/compute/serverless/) · [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types) · [Photon](https://docs.databricks.com/aws/en/compute/photon)

---

## The three top-level categories

| Category | Definition | Runs in |
|---|---|---|
| **Serverless** | "On-demand, automatically managed compute that scales based on your workload requirements" | **Databricks account** |
| **Classic** | "Provisioned compute resources that you create, configure, and manage for your workloads" | **Your cloud account** |
| **SQL warehouses** | "Optimized compute resources for specific use cases and advanced functionality" | Depends on type (below) |

---

## Classic compute types

| Type | Purpose | Lifecycle | Cost |
|---|---|---|---|
| **All-purpose** | Interactive work — notebooks, exploration, collaborative analysis | Persists until terminated; can be shared and manually restarted | **Highest DBU rate** |
| **Jobs compute** | Runs an automated job | **Created when the job starts, terminated when it ends** | **Cheaper DBU rate than all-purpose** |
| **Lakeflow pipelines compute** | Runs declarative pipelines | Managed with the pipeline | — |

> ⭐ **Exam reflex:** "scheduled / automated / production job" → **jobs compute**, never all-purpose. Running production work on all-purpose compute is the classic wrong answer.

### Who can create compute

| User | Capability |
|---|---|
| Workspace admins | Create any compute type |
| Users with **"Unrestricted cluster creation"** entitlement | Access all configuration options |
| Everyone else | Only via **assigned policies** with preset configurations |

---

## Serverless compute

Databricks-managed service to "quickly connect to on-demand computing resources" with **no infrastructure to provision** in your cloud account.

### Available for

- **Notebooks** — interactive development
- **Jobs / workflows** — scheduled and triggered tasks
- **Lakeflow pipelines**
- **SQL warehouses** (configured separately)
- Plus: model training, data quality monitoring, predictive optimization

### Benefits

- "Speeds up start-up and scaling times, **minimizes idle time**"
- No compute infrastructure to manage
- Multiple security layers, designed for enterprise use
- **Always on the latest runtime, upgraded automatically**

### Requirement

Legacy workspaces **without Unity Catalog must upgrade** to use serverless.

> ⚠️ Serverless has substantial limitations — see `08-serverless-limitations.md`. They are heavily tested.

---

## SQL warehouse types ⭐ memorize this table

| Feature | **Serverless** | **Pro** | **Classic** |
|---|---|---|---|
| **Photon engine** | ✓ | ✓ | ✓ |
| **Predictive I/O** | ✓ | ✓ | ✗ |
| **Intelligent Workload Management** | ✓ | ✗ | ✗ |
| **Startup time** | **2–6 seconds** | ~4 minutes | ~4 minutes |
| **Compute location** | **Databricks account** | Your AWS account | Your AWS account |

### When to use each

| Type | Use when |
|---|---|
| **Serverless** | Default choice. Rapid up/downscaling, variable query demand handled via AI-driven resource management. Ideal for **ETL, BI, and exploratory analysis**. |
| **Pro** | Serverless **isn't available in your region**, or you need **custom networking** (hybrid architectures, database federation). |
| **Classic** | Entry-level performance with basic Photon; suitable for interactive data exploration queries. |

### Lakehouse Real-Time (Beta)

A **serverless variant** targeting **sub-second read queries** for high-concurrency analytical workloads. **Supports SELECT operations only.**

---

## Photon

"The Databricks-native **vectorized query engine**" — replaces the JVM-based Spark SQL execution engine with a **native C++ runtime**, processing data in **columnar batches** instead of row-by-row.

### Accelerates

SQL workloads · DataFrame API calls · ETL pipelines · **stateless** streaming

### Benefits

- Up to **5x better price/performance** for analytics vs. competing cloud data warehouses (TPC-DS benchmarks)
- Eliminates **garbage collection pauses, JIT warm-up delays, and memory overhead**
- Improves joins, shuffles, write performance, and scan efficiency (filter pushdown, dictionary pruning)
- **Transparent** — works with existing SQL and DataFrame code in Python, R, Scala, Java, **no changes needed**

### Supported operations

Scans (Parquet, Delta, CSV, JSON) · filters · aggregations · hash joins · window functions · writes to Delta/Parquet.
Data types: numeric, string, date, timestamp, and complex types (structs, arrays).

### ⚠️ NOT supported

**UDFs · RDD APIs · Dataset APIs · stateful streaming**

When Photon hits an unsupported operation it "**transparently falls back to the Spark runtime**."

Queries completing in **under two seconds** typically see minimal improvement.

### Where it's on by default

Serverless compute · SQL warehouses · serverless Lakeflow pipelines · classic all-purpose and jobs compute — **enabled by default on Databricks Runtime 9.1 LTS and above**.

### 💰 Cost

Instance types using Photon "**consume DBUs at a different rate** than the same instance type running the non-Photon runtime." Faster, but not free.

---

## 🔑 Remember

- Three categories: **serverless · classic · SQL warehouses**
- Classic types: **all-purpose · jobs · Lakeflow pipelines**
- **Jobs compute is cheaper than all-purpose** and is **ephemeral** (dies with the job)
- Serverless available for: **notebooks, jobs, pipelines, SQL warehouses**
- **Serverless requires Unity Catalog**
- SQL warehouse startup: **serverless 2–6 seconds** vs. **pro/classic ~4 minutes**
- **Predictive I/O: serverless + pro.** **Intelligent Workload Management: serverless only.** **Photon: all three.**
- Serverless SQL compute runs in the **Databricks** account; pro/classic in **yours**
- Photon = **vectorized C++ engine, columnar batches**, default on **DBR 9.1 LTS+**
- Photon **falls back to Spark** for **UDFs, RDDs, Datasets, stateful streaming**
- Photon **changes the DBU rate** and does little for **sub-2-second** queries
- **Lakehouse Real-Time (Beta) = serverless, sub-second, SELECT only**

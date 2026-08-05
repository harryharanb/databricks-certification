# 2.8 — JDBC / ODBC & REST Clients

> **Objective:** Use **JDBC/ODBC or REST clients in notebooks** to land data into cloud storage or directly into Unity Catalog–governed tables, **usually orchestrated and scheduled with Lakeflow Jobs**.

> ⚠️ Note the objective's own framing: this is the **manual, code-it-yourself** path — the bottom of the ETL stack. It's what you use when no connector fits.

---

## ⭐⭐ Three ways to reach an external database — know which works where

This is the part that trips people up, because the right pattern **depends on your compute type**.

| Approach | How credentials are supplied | Works on **serverless**? |
|---|---|---|
| **1. Bundled connectors** | Connection options | ✅ **Yes** |
| **2. Unity Catalog JDBC connection** | ⭐ **A UC `CONNECTION` securable** | ✅ **Yes** |
| **3. Raw JDBC with inline credentials** | `url` / `user` / `password` as Spark options | ⚠️ **No** — UC is required for external data sources on serverless |

> ⭐⭐ **The serverless limitation "You must use Unity Catalog to connect to external data sources" does NOT mean JDBC is unavailable on serverless.** It means the **driver and credentials must be governed through Unity Catalog** rather than passed inline.

---

## 1. Bundled connectors

Databricks Runtime ships optimized connectors for common sources:

**PostgreSQL · SQL Server · MySQL/MariaDB · Snowflake · Amazon Redshift · Google BigQuery · Azure Synapse · HTTP**

> ⭐ **These are exactly the source names in the serverless "supported read data sources" list** (`MYSQL`, `POSTGRESQL`, `SQLSERVER`, `REDSHIFT`, `SNOWFLAKE`, `SQLDW`, `BIGQUERY`, …) — that's what makes those reads possible on serverless.

- ⭐ **Writes on serverless are supported for PostgreSQL, SQL Server, MySQL, Snowflake, and Redshift**
- ⚠️ Spark options for bundled sources are restricted to **`query`, `dbtable`, and connector-specific options**

---

## 2. Unity Catalog JDBC connection ⭐

For databases **without** a bundled connector. A JDBC connection is "a **securable object in Unity Catalog** that specifies the **JDBC driver, the URL path, and credentials** for accessing an external database" — governed access that **hides connection credentials from querying users**.

### Create the connection

```sql
CREATE CONNECTION <name> TYPE JDBC
ENVIRONMENT (java_dependencies '["/Volumes/<catalog>/<schema>/<volume>/<driver>.jar"]')
OPTIONS (
  url 'jdbc:<database_URL>',
  user '<user>',
  password '<password>',
  externalOptionsAllowList 'dbtable,query,partitionColumn,lowerBound,upperBound,numPartitions'
);
```

⭐ The **driver JAR is uploaded to a Unity Catalog volume** first, then read and installed **in an isolated sandbox** at query time. OAuth M2M is also supported (`client_id`, `client_secret`, `oauth_scope`, `token_endpoint`, …).

### Query through it

```python
df = (spark.read.format("jdbc")
      .option("databricks.connection", "<connection-name>")
      .option("query", "SELECT * FROM <table>")
      .load())
```

SQL equivalent uses the **`remote_query()`** function.

### ⭐ Supported compute

- ✅ **Serverless compute**
- ✅ **Standard clusters** — DBR **17.3 LTS+**
- ✅ **Dedicated clusters** — DBR **17.3 LTS+**
- ✅ **SQL warehouses** — Pro or serverless, version **2025.35+**

### Read vs. write

| | Support |
|---|---|
| **Read** | ✅ Fully supported — Spark Data Source API and `remote_query()` |
| **Write** | ⚠️ **Spark Data Source API only**; "supports reading data and **appending or overwriting entire tables, not row-level modifications**." `remote_query()` does **not** support writes |

### Requirements & limitations ⭐

**Requirements:** Unity Catalog–enabled workspace · **network connectivity from compute to the target database** · **`CREATE CONNECTION`** privilege on the metastore · **`READ VOLUME`** access for querying users.

**Limitations:** ⭐ **400 MiB memory limit** for the JDBC driver · **no arbitrary DML** (`UPDATE`, `DELETE`) · URL/host **cannot be overridden at query time** · **SSL certificates unsupported** · **foreign catalogs incompatible** · ⚠️ **target database and Databricks workspace cannot be in the same VPC**.

---

## 3. Raw JDBC with inline credentials (classic compute)

The traditional pattern — fine on classic compute, ⚠️ **not on serverless**:

```python
df = (spark.read
  .format("jdbc")
  .option("url", "<jdbc-url>")
  .option("dbtable", "<table>")
  .option("user", "<user>")
  .option("password", "<password>")
  .load())
```

Required: **format (`jdbc`) · url · dbtable · credentials**.

> ⭐ **Databricks recommends storing credentials in secrets**, not in the JDBC URL. (A UC connection is better still — it removes credential handling from user code entirely.)

### Writes

Same configuration with `.write`. Three modes: **create (default) · append · overwrite**.

⚠️ **Custom third-party Spark JARs can only be installed on dedicated clusters.** For serverless or standard clusters, use **bundled connectors or UC JDBC connections**.

---

## Parallelism options ⭐

By default a JDBC read is **single-threaded** — one connection pulling everything. To parallelize:

| Option | Purpose |
|---|---|
| **`partitionColumn`** | A **uniformly distributed** column used to split the query |
| **`lowerBound`** / **`upperBound`** | The data range boundaries for splitting |
| **`numPartitions`** | Number of **simultaneous queries** against the source |

> ⚠️ "Setting `numPartitions` to a high value on a large cluster **can result in negative performance for the remote database**."

**Best practices:**
- ⭐ **Avoid `numPartitions` above 50**
- ⭐ Select an **indexed column** for `partitionColumn`
- Use **VPC peering** for cloud connectivity

---

## `fetchSize`

Balances **latency against memory usage**:

- **Too low** → excessive round trips
- **Too high** → memory errors

> Docs example: "**Oracle's default `fetchSize` is 10.** Increasing it to **100** reduces the number of total queries that need to be executed **by a factor of 10**."

Tune based on **column count, data types, and string lengths**.

---

## Query pushdown

Push complex filtering **down to the source database** by putting a SQL subquery in `dbtable`:

```python
.option("dbtable", "(SELECT id, ts FROM orders WHERE ts > '2026-01-01') AS t")
```

This **reduces data transfer** — the source does the filtering.

---

## ⚠️ Don't confuse these three things

The docs use "JDBC" in several places for genuinely different features. Keep them apart:

| Feature | What it is | Exam relevance |
|---|---|---|
| ⭐ **UC JDBC connection** | A **`CONNECTION` securable** holding driver + URL + credentials, queried with `spark.read.format("jdbc").option("databricks.connection", …)` | ⭐ The **modern** way to do the objective's "JDBC in notebooks", and the **only** way on serverless |
| **Raw JDBC (inline credentials)** | `spark.read.format("jdbc").option("url", …).option("user", …)` | The traditional pattern — ⚠️ **classic compute only** |
| ⚠️ **Legacy query federation** | An older **"experimental"** framework the `/connect/external-systems/jdbc` page describes | ⚠️ Superseded; **Lakehouse Federation** is its modern successor |

> ⚠️ **Lakehouse Federation was REMOVED from the May 2026 exam** — don't invest study time in foreign catalogs. But note that a **UC JDBC connection is NOT Lakehouse Federation**: they're different mechanisms, and the docs explicitly state UC JDBC connections are **incompatible with foreign catalogs**.

⭐ **For the exam**, the objective wording ("use JDBC/ODBC or REST clients in notebooks … orchestrated and scheduled with Lakeflow Jobs") is satisfied by any of these. The compute-type nuance above matters more in **real work** than on the exam — but knowing that **serverless requires UC-governed credentials** is a fair test of the serverless limitations in Domain 1.

---

## The orchestration half of the objective

The objective ends: "**usually orchestrated and scheduled with Lakeflow Jobs**."

The intended pattern is:

```
Notebook with JDBC/REST client code
        ↓
Lands data in cloud storage OR directly into a UC table
        ↓
Wrapped in a notebook task in a Lakeflow Job
        ↓
Scheduled (cron / file arrival / table update)
```

> **Exam reflex:** REST API or JDBC pull with no managed connector available → **notebook task in a Lakeflow Job on a schedule**. Details in Domain 4.

---

## REST clients

No dedicated connector exists for arbitrary REST APIs. The pattern:

1. Call the API from a notebook (e.g. `requests` in Python)
2. Land the raw response — often **JSON to a Unity Catalog volume** (bronze)
3. Pick it up incrementally with **Auto Loader** or **`read_files`**
4. Schedule the whole thing with **Lakeflow Jobs**

> ⭐ This two-step (**land raw → ingest incrementally**) is the idiomatic answer, and it's why the objective says "land data into cloud storage **or** directly into UC tables."

---

## 🔑 Remember

- ⭐⭐ **Three ways to reach an external DB: bundled connectors · UC JDBC connection · raw inline JDBC**
- ⭐⭐ **Serverless CAN query external databases** — via **bundled connectors** or a **UC JDBC connection**. What it can't do is **inline `url`/`user`/`password`**
- ⭐ "Must use Unity Catalog for external data sources" = **credentials and driver must be UC-governed**, not "no JDBC"
- ⭐ Bundled connectors: **PostgreSQL · SQL Server · MySQL/MariaDB · Snowflake · Redshift · BigQuery · Azure Synapse · HTTP**
- ⭐ **Serverless writes** supported for **PostgreSQL, SQL Server, MySQL, Snowflake, Redshift**
- ⭐ **UC JDBC connection** = `CREATE CONNECTION … TYPE JDBC`, **driver JAR in a UC volume**, queried via **`.option("databricks.connection", …)`** or **`remote_query()`**
- ⭐ Supported on **serverless · standard/dedicated (DBR 17.3 LTS+) · SQL warehouses (Pro/serverless 2025.35+)**
- ⭐ UC JDBC writes: **append or overwrite whole tables only — no row-level DML**; `remote_query()` is **read-only**
- ⭐ UC JDBC limits: **400 MiB driver memory · no SSL certs · foreign catalogs incompatible · DB and workspace can't share a VPC**
- Raw JDBC read needs: **format `jdbc` · url · dbtable · user/password** — ⚠️ **classic compute only**
- ⭐ **Store credentials in secrets**, never in the URL (a UC connection is better still)
- Write modes: **create (default) · append · overwrite**
- ⚠️ **Custom third-party Spark JARs → dedicated clusters only**
- Parallelism trio: ⭐ **`partitionColumn` + `lowerBound`/`upperBound` + `numPartitions`**
- ⭐ **Keep `numPartitions` ≤ 50**; use an **indexed** `partitionColumn`
- High `numPartitions` **hurts the remote database**
- **`fetchSize`**: too low → round trips, too high → OOM. **Oracle default is 10.**
- **Query pushdown** = SQL subquery inside `dbtable` → less data transferred
- ⚠️ **UC JDBC connection ≠ Lakehouse Federation** — different mechanisms, and **Lakehouse Federation is off the exam**
- REST/JDBC ingestion is **orchestrated with Lakeflow Jobs**
- Idiomatic REST pattern: **land raw JSON to a volume → Auto Loader picks it up → scheduled by a Job**

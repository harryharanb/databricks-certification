# 1.8 — Serverless Limitations ⭐

> **Objective:** Understand the platform's compute services, including their characteristics and **limitations**.
>
> Source: [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)

**This is the highest-yield page in Domain 1.** "Which compute?" questions are frequently decided by a single serverless limitation buried in the scenario.

---

## The one-line filter

> If a scenario requires an **init script**, an **instance pool**, the **Spark UI**, **RDDs**, **R**, **caching**, or a **custom Spark config** → it **cannot** be serverless. Use **classic compute**.

---

## Languages & APIs

| Limitation |
|---|
| ❌ **R is not supported** |
| ❌ **Scala and R prohibited in serverless notebooks** |
| ❌ "**Only Spark Connect APIs are supported. Spark RDD APIs are not supported**" |
| ⚠️ Rows from `spark.createDataFrame` cannot exceed **128 MB** |
| ⚠️ **ANSI SQL is the default** — opt out with `spark.sql.ansi.enabled = false` |

---

## Observability

| Limitation |
|---|
| ❌ "**The Spark UI is not available**" |
| ❌ "**Spark logs are not available**" — only client-side application logs |
| ❌ No event logs |

> ⭐ Domain 6 (Troubleshooting) tests reading the **Spark UI** for skew and spill. Those scenarios therefore imply **classic compute**.

---

## Compute configuration

**All unsupported on serverless:**

- ❌ **Compute policies**
- ❌ **Init scripts**
- ❌ **Compute-scoped libraries**
- ❌ **Instance pools**
- ❌ **Event logs**
- ❌ **Most Spark configs**
- ❌ **Environment variables**
- ❌ **Databricks Container Services**

---

## Data access & storage

| Limitation |
|---|
| ⚠️ **Unity Catalog is required** for external data sources |
| ⚠️ "**Access to DBFS is limited.** Use **Unity Catalog volumes or workspace files** instead" |
| ❌ **DBFS mounts with AWS instance profiles** prohibited |
| ❌ **Maven coordinates** unsupported |
| ❌ **Global temp views** unsupported |
| ❌ **Hive SerDe tables** not supported |
| ❌ Hive variable syntax (`${env:var}`, `${configName}`) — use `DECLARE`/`SET VARIABLE` and SQL session variables |

---

## Caching — all unsupported

| Unsupported |
|---|
| `df.cache()` |
| `df.persist()` |
| `df.checkpoint()` |
| `spark.catalog.cacheTable()` |
| …and the equivalent SQL commands |

> "Dataframe and SQL cache APIs are not supported."

---

## User-defined functions

| Limitation |
|---|
| ❌ "**UDFs cannot access the internet**" |
| ⚠️ Custom code (UDFs, `map`, `mapPartitions`) limited to **1 GB memory** |
| ❌ `CREATE FUNCTION (External)` not supported |
| ❌ Scala UDFs incompatible with higher-order functions |

---

## Streaming triggers

| Supported | Not supported |
|---|---|
| ✅ `Trigger.AvailableNow()` | ❌ `Trigger.Continuous(interval)` |
| ✅ `Trigger.Once()` *(deprecated)* | ❌ `Trigger.ProcessingTime(interval)` |

> ⭐ Memorize this split — it's a clean, testable fact. **AvailableNow works; ProcessingTime and Continuous don't.**

---

## Notebooks

- ❌ Scala and R prohibited
- ❌ "**JAR libraries are not supported in notebooks**"
- ⚠️ Notebook-scoped libraries **not cached across sessions**
- ❌ Temp table/view sharing disabled
- ⚠️ Default format is `.ipynb`; source format may cause issues
- ❌ Notebook tags unsupported

---

## Jobs

| Limitation |
|---|
| ⭐ **Maximum runtime: 7 days** — longer runs are terminated |
| ❌ "Task libraries are not supported for notebook tasks" |
| ⚠️ Task logs **not isolated per run** |
| ⚠️ Default query timeout: none — configure via `spark.databricks.execution.timeout` |

---

## Networking

- Cross-workspace access restricted to the **same region** without IP ACLs or PrivateLink
- Databricks Container Services unsupported

---

## Supported data sources

**DML (write / update / delete):**
`CSV · JSON · AVRO · DELTA · KAFKA · PARQUET · ORC · TEXT · UNITY_CATALOG · BINARYFILE · XML · SIMPLESCAN · ICEBERG`

**Read (all of the above, plus):**
`MYSQL · POSTGRESQL · SQLSERVER · REDSHIFT · SNOWFLAKE · SQLDW · DATABRICKS · BIGQUERY · ORACLE · SALESFORCE · SALESFORCE_DATA_CLOUD · TERADATA · WORKDAY_RAAS · MONGODB`

> Pattern: **file formats and Kafka are read+write; external databases are predominantly read.**

### ⭐⭐ Yes — serverless CAN query external databases

Those database names in the read list are real: **serverless is not cut off from MySQL, Postgres, Snowflake, and friends.** The limitation that governs this is:

> "You **must use Unity Catalog** to connect to external data sources."

⭐ That means the **driver and credentials must be UC-governed** — *not* that JDBC is unavailable. Two working paths on serverless:

| Path | Detail |
|---|---|
| ⭐ **Bundled connectors** | PostgreSQL, SQL Server, MySQL/MariaDB, Snowflake, Redshift, BigQuery, Azure Synapse, HTTP — these are the names in the read list above. ⭐ **Writes on serverless** work for **PostgreSQL, SQL Server, MySQL, Snowflake, Redshift**. |
| ⭐ **Unity Catalog JDBC connection** | `CREATE CONNECTION … TYPE JDBC` with the **driver JAR in a UC volume**, queried via `.option("databricks.connection", "<name>")`. **Explicitly supported on serverless.** |

⚠️ **What genuinely doesn't work on serverless:** passing **`url` / `user` / `password` inline** as Spark options, and installing **custom third-party Spark JARs** (dedicated clusters only).

> Full detail → [`../02-ingestion/08-jdbc-rest.md`](../02-ingestion/08-jdbc-rest.md)

---

## 🔑 Remember — the serverless "cannot" list

```
NO  R              NO  RDD APIs        NO  Spark UI
NO  Scala (nb)     NO  init scripts    NO  Spark logs
NO  caching        NO  pools           NO  policies
NO  Maven          NO  global temp views
NO  env vars       NO  most Spark configs
NO  Hive SerDe     NO  JARs in notebooks
```

Plus the numbers:
- **UDF memory cap: 1 GB** · **UDFs have no internet access**
- **`createDataFrame` row cap: 128 MB**
- **Job max runtime: 7 days**
- **Unity Catalog required**; **DBFS limited** → use **UC volumes / workspace files**
- **ANSI SQL on by default**
- Streaming: **`AvailableNow` ✓ / `ProcessingTime` ✗ / `Continuous` ✗**

And one important **non**-limitation:

- ⭐⭐ **Serverless CAN read (and often write) external databases** — via **bundled connectors** or a **UC JDBC connection**. "Must use Unity Catalog for external data sources" means **UC-governed credentials**, ⚠️ **not "no JDBC."** Only **inline `url`/`user`/`password`** is blocked.

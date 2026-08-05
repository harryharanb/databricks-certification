# 2.8 — JDBC / ODBC & REST Clients

> **Objective:** Use **JDBC/ODBC or REST clients in notebooks** to land data into cloud storage or directly into Unity Catalog–governed tables, **usually orchestrated and scheduled with Lakeflow Jobs**.

> ⚠️ Note the objective's own framing: this is the **manual, code-it-yourself** path — the bottom of the ETL stack. It's what you use when no connector fits.

---

## JDBC reads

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

> ⭐ **Databricks recommends storing credentials in secrets**, not in the JDBC URL.

### Writes

Same configuration with `.write`. Three modes: **create (default) · append · overwrite**.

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

## ⚠️ Status of JDBC federation

The docs note this is **"experimental"** functionality within a **"legacy query federation"** framework, with **Lakehouse Federation recommended as the modern alternative** where available.

> ⚠️ **But: Lakehouse Federation was REMOVED from the May 2026 exam.** So for exam purposes, know **JDBC as written in the objective** — reading from external databases in a notebook, scheduled with Lakeflow Jobs — and don't invest time in Lakehouse Federation.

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

- JDBC read needs: **format `jdbc` · url · dbtable · user/password**
- ⭐ **Store credentials in secrets**, never in the URL
- Write modes: **create (default) · append · overwrite**
- Parallelism trio: ⭐ **`partitionColumn` + `lowerBound`/`upperBound` + `numPartitions`**
- ⭐ **Keep `numPartitions` ≤ 50**; use an **indexed** `partitionColumn`
- High `numPartitions` **hurts the remote database**
- **`fetchSize`**: too low → round trips, too high → OOM. **Oracle default is 10.**
- **Query pushdown** = SQL subquery inside `dbtable` → less data transferred
- JDBC federation is **experimental/legacy**; ⚠️ **Lakehouse Federation is off the exam**
- REST/JDBC ingestion is **orchestrated with Lakeflow Jobs**
- Idiomatic REST pattern: **land raw JSON to a volume → Auto Loader picks it up → scheduled by a Job**

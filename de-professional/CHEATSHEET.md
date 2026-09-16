# 🔁 Professional — Pre-Exam Cheat Sheet

**59 questions · 120 minutes · no weightings published.** Covers the **delta over Associate only**.

⚠️ **Read the Associate cheat sheets too** — this exam assumes all of that, cold.
[Platform](../de-associate/01-platform/CHEATSHEET.md) · [Ingestion](../de-associate/02-ingestion/CHEATSHEET.md) · [Transformation](../de-associate/03-transformation/CHEATSHEET.md) · [Jobs](../de-associate/04-lakeflow-jobs/CHEATSHEET.md) · [CI/CD](../de-associate/05-cicd/CHEATSHEET.md) · [Troubleshooting](../de-associate/06-troubleshooting/CHEATSHEET.md) · [Governance](../de-associate/07-governance/CHEATSHEET.md)

---

## Numbers ⭐

| Fact | Value |
|---|---|
| Statistics columns — **external** tables | **first 32** |
| Statistics columns — **managed** tables | **no limit** (predictive optimization picks) |
| Delta history retention (default) | **30 days** |
| Time travel after `VACUUM` | **7 days** |
| System tables retention | **365 days** (⚠️ `node_timeline` **90**) |
| `billing.usage` delay | **up to 24 h** |
| Deletion vectors — with Photon | **DBR 12.2 LTS** all ops |
| Deletion vectors — without Photon | 12.2 `DELETE` · 14.1 `UPDATE` · **14.3 `MERGE`** |
| Deletion vector **reads** | DBR **12.2 LTS+** |
| Automatic CDF | **DBR 18 LTS+** + row tracking |
| `assertDataFrameEqual` | `checkRowOrder=False`, `rtol=1e-05`, `atol=1e-08` |
| Liquid clustering keys | max **4** |

---

## §1 Python & testing

- ⭐ **Logic in an importable package; notebooks are thin wrappers** — that's what makes tests possible
- **`python_wheel_task`** for production; build via bundle **`artifacts`**
- Libraries: ⭐ **pin versions** · wheels in **UC volumes** · ⚠️ cluster-scoped install **at startup, restart after changes**
- ⚠️ Serverless: **no compute-scoped libraries, no Maven, no JARs**; notebook-scoped **not cached across sessions**
- ⭐ UDF order: **built-in → SQL UDF → Pandas UDF → Python UDF**
- ⭐ **Pandas UDF = `pd.Series → pd.Series`**, batched via Arrow; ⚠️ **Photon does NOT accelerate UDFs**
- ⚠️ Serverless UDFs: **1 GB memory, no internet**

### AUTO CDC ⭐⭐
```sql
CREATE FLOW f AS AUTO CDC INTO target FROM stream(src)
KEYS (id) APPLY AS DELETE WHEN op = 'DELETE'
SEQUENCE BY ts
STORED AS SCD TYPE 2;
```
- ⚠️ **Never standalone** — always `CREATE FLOW <name> AS ...`, against an empty target
- ⚠️ **Clause order is fixed**: `KEYS` → `APPLY AS DELETE/TRUNCATE WHEN` → `SEQUENCE BY` → `STORED AS` — reversing the last two is a parse error
- ⭐ **`AUTO CDC`** = SQL + Python · ⭐ **`AUTO CDC FROM SNAPSHOT` = Python only**
- **Type 1 overwrites; Type 2 versions** → **`__START_AT` / `__END_AT`**; ⭐ **`__END_AT IS NULL` = current**
- ⭐ **`SEQUENCE BY` handles out-of-order events**; must be sortable, no NULLs
- Requires **serverless pipelines or Pro/Advanced**
- ⚠️⭐⭐ **Cannot stream from an AUTO CDC target** — read its **change feed**
- ⚠️ **`FROM SNAPSHOT` incompatible with expectations**

### Testing ⭐⭐
- **`assertDataFrameEqual`** = data + schema · **`assertSchemaEqual`** = names, types, **nullability**
- ⭐ **`checkRowOrder=False`** by default — ordering is non-deterministic
- ⚠️⭐⭐ **`assertDataFrameEqual` calls `.collect()`** → **driver OOM** on real data. Small fixtures only
- ⭐ **`DataFrame.transform`** is in the objective **for testability**

### Streaming vs pipelines
- **Structured Streaming = imperative, you own checkpoints. Pipelines = declarative**
- Pipelines add **expectations, lineage, retries, event log, AUTO CDC**
- ⭐ Structured Streaming for **unsupported sinks, custom state, `foreachBatch`**
- ⚠️ Serverless: **`AvailableNow` only**
- ⭐⭐ **Micro-batches are SEQUENTIAL** — shorter interval = **smaller batches**, not parallel ones
- ⚠️ **Trigger interval is NOT checkpoint state** — it can change freely

### Compute
- ⭐ **Tasks in one job can use different compute**
- ⭐ **Driver OOM → bigger driver**, not more workers; ⚠️ can't set memory configs on serverless
- ⭐ **Serverless auto-retries** — **`max_retries: 0`** for non-idempotent tasks

---

## §2 Ingestion 🔗

Almost all Associate material. New:
- ⭐⭐ **Streaming reads REQUIRE an append-only source** — the real reason bronze is append-only
- ⭐⭐ **Batch vs streaming = the TRIGGER**, same code
- Deletes downstream: **`skipChangeCommits`** (ignores them) / full refresh / soft-delete
- ⭐ **Land CDC events append-only; apply with AUTO CDC downstream**

---

## §3 Transformation

### Window functions ⭐
- **`row_number`** unique · **`rank`** skips · **`dense_rank`** doesn't
- ⭐⭐ **Default frame WITH `orderBy` = running total; WITHOUT = whole partition**
- ⭐ **`rowsBetween` = rows; `rangeBetween` = values** (ties count once). **`RANGE` is default**
- ⚠️ **`last_value` returns the current row** under the default frame
- ⚠️ **No `partitionBy` = single partition** — global sort onto one executor
- ⭐ **`QUALIFY`** filters window results without a subquery

### Quarantine ⭐
- ⭐⭐ **Drop from target AND keep in a parallel table** — pipeline survives, evidence survives
- ⭐ Define rules **once**, derive valid/invalid; record **which rule failed** + source file
- ⚠️ **Two output streams = two checkpoints**
- Two bad-data categories: **`_rescued_data`** (schema) + **your filter** (business rules)

---

## §4 Sharing & Federation ⭐⭐ ALL NEW

⚠️ **Removed from the Associate in May 2026 — core here.**

⭐ **Delta Sharing = OUTBOUND. Lakehouse Federation = INBOUND.**

| | **D2D** | **D2O** |
|---|---|---|
| Recipient needs | ⭐ **UC workspace** | ⭐ **Nothing** |
| Auth | ⭐ **None to manage** | **Bearer token** or **OIDC** |
| ⭐ Notebooks / volumes / models | ✅ | ❌ |
| ⭐ **Dynamic views** | ✅ | ❌ |
| Tools | Databricks | Spark, **Pandas**, **Power BI** |

- **Provider · Recipient · Share** — shares are **READ-ONLY**; both are UC securables
- ⭐ **No egress cost within a region**; **SecureConnect** for cross-region

### Federation
- ⭐⭐ **Query federation** (JDBC, remote compute) vs. **catalog federation** (object storage, ⭐ **Databricks compute only, cheaper**)
- Query: MySQL, Postgres, Teradata, Oracle, Redshift, Salesforce Data 360, Snowflake, SQL Server, Synapse, BigQuery, Databricks
- ⭐ Catalog: **legacy Hive metastore, external Hive, AWS Glue**, Salesforce Data 360, Snowflake → **the Hive migration path**
- ⚠️⭐ **Both READ-ONLY. Neither migrates data.** Governance is **table-level**

---

## §5 Monitoring & Alerting

### System tables ⭐⭐
- ⭐ Four schemas map to the objective: **`billing`** cost · **`access`** audit/lineage · **`compute`** utilization · **`lakeflow`** workloads
- Requires **UC**; queryable from a UC workspace, ⭐ **covers all regional workspaces**
- Needs **`USE CATALOG` + `USE SCHEMA` + `SELECT`**
- ⭐ **`lakeflow.job_run_timeline`** = historical baselines across **every** job

### Pipeline event log ⭐⭐
- Hidden Delta table **`event_log_{pipeline_id}`**; query **`event_log(<id>)`**; ⭐ **publish it** to alert on it
- ⭐ Create a **VIEW before granting access**; ⚠️ **never delete it**
- Types: **`flow_progress`** (quality) · **`update_progress`** (state) · **`flow_definition`** (lineage)
- ⭐⭐ Quality at **`details:flow_progress.data_quality`** — passed / failed / **dropped_records**
- ⭐⭐ **`planning_information`** explains **why an MV chose full vs incremental refresh**

### SQL Alerts ⭐
- ⭐⭐ **Job notifications catch failures; SQL Alerts catch success with wrong data**
- Patterns: quarantine growth · expectation failures · ⭐ **freshness** · volume anomaly · ⭐ **referential integrity** (because FK isn't enforced)
- ⭐⭐ **Expectations act inside per record; SQL Alerts act outside on the result**

---

## §6 Cost & Performance

### Deletion vectors ⭐
- ⭐⭐ **Mark rows deleted in metadata instead of rewriting the file**; reads apply DVs at query time
- Benefit **DELETE / UPDATE / MERGE**; ⭐ Iceberg v3 has them by default
- ⭐ **`REORG TABLE … APPLY (PURGE)`** physically applies them; `purgeMode = rows` for large tables
- ⚠️⭐⭐ **The row is still in the Parquet file** — `DELETE` alone ≠ GDPR erasure

### Data skipping ⭐
- Stats = **min/max, null count, record count** per file
- ⭐⭐ **External = first 32 columns. Managed = no cap**
- ⭐ **`delta.dataSkippingStatsColumns`** names exact columns; ⚠️ **future writes only** — `ANALYZE TABLE` to recompute
- ⚠️ **Long strings truncated** → useless for skipping
- ⭐⭐ **Statistics without collocation skip nothing**

### CDF ⭐⭐
- **Automatic** (DBR 18 LTS+, row tracking) vs **legacy** (`delta.enableChangeDataFeed`)
- ⭐ **`_change_type`** (`insert` / `update_preimage` / `update_postimage` / `delete`) · `_commit_version` · `_commit_timestamp`
- ⭐⭐ **An UPDATE = TWO rows**
- **`table_changes(t, start, end)`** / `.option("readChangeFeed","true")`
- ⭐⭐ **Exists because you can't stream from an AUTO CDC target**
- ⚠️ **Incompatible with row filters and column masks**; ⭐ **can't read CDF from an MV**

### Query profile
- ⭐⭐ **Works on serverless; the Spark UI does not**
- **BroadcastHashJoin** good · **SortMergeJoin** costly · ⚠️ **CartesianProduct = missing join condition**
- ⭐⭐ **Diagnose in order: skipping → operators → skew → compute**

---

## §7 Security & Compliance ⭐

- ⭐⭐ **Pseudonymization is reversible and STILL personal data; anonymization is not reversible**
- **Hashing/tokenization pseudonymize; suppression/generalization anonymize**
- ⭐ Deterministic hashing **preserves joins**; ⚠️ unsalted = **dictionary-attackable**; salting **breaks joins**
- ⭐ Apply in **silver, not bronze** — bronze must stay reprocessable

### ⭐⭐ DELETE does not delete
```
DELETE  →  REORG TABLE APPLY (PURGE)  →  VACUUM
```
- ⭐ History **30 days**; time travel **7 days** after `VACUUM`
- ⭐⭐ **`gdpr_control_table`** pattern — one row per request
- ⭐⭐ **Delete from BRONZE first, then propagate**
- ⭐⭐ **MVs propagate deletions automatically; streaming tables need `skipChangeCommits` or full refresh**

### Secrets
- ⭐⭐ **Automatically REDACTED in output** — `print(secret)` shows `REDACTED`, value still works
- ⚠️ Non-interactive — no input box
- ⭐ **Widgets for config, secrets for credentials**
- ⚠️⭐⭐ **Redaction does NOT follow a secret written into a table**

---

## §8 Governance 🔗

- ⭐ **`BROWSE`** = discovery without `USE CATALOG`/`USE SCHEMA` or data access
- ⭐⭐ **Best comment states the GRAIN**
- ⭐ **Tags do discovery AND ABAC enforcement**; ⚠️ **tags don't survive `CLONE`**
- ⭐ **`system.access.column_lineage`** → "where did this column go?"

---

## §9 Debugging & Deploying 🔗

- ⭐⭐ **Parameter overrides repair with DIFFERENT inputs** — plain repair assumes the environment was wrong
- ⭐ **Parameterize the date**; `{{job.start_time.iso_date}}` as an overridable default
- ⚠️ Repairs rerun **from the beginning** — be idempotent
- ⭐⭐ **On serverless there is no Spark UI** — query profile + event log only

---

## §10 Data Modeling ⭐⭐

- ⭐⭐ **Facts → streaming tables · Dimensions → AUTO CDC · Aggregates → materialized views**
- ⭐ **Grain first**; ⭐ prefer **star over snowflake**
- ⚠️ SCD 2 joins need **event time between `__START_AT` and `__END_AT`**, not just the key
- ⭐⭐ **Partition on LOW cardinality (a date)** — never IDs or timestamps

### Clustering vs partitioning ⭐
- ⭐⭐ **Clustering keys change without rewriting data; partition keys don't**
- ⭐⭐ **Z-ORDER is NOT idempotent** and **degrades with multiple columns**
- ⚠️ All three are **mutually exclusive**

### CLONE ⭐⭐
- ⭐ **Bare `CLONE` = DEEP**
- **DEEP** = data + metadata, independent · **SHALLOW** = metadata only, depends on source files
- ⚠️ Neither copies **Delta history, description, commit metadata, or ⭐ UC TAGS** (→ ABAC protection lost)
- ⚠️⭐⭐ **`VACUUM` on the source breaks a shallow clone** → `FileNotFoundException`
- ⭐⭐ **For a live filtered/renamed projection use a VIEW, not a clone** (Q8)

### Metastore ops ⭐
- ⭐⭐ **`RENAME TO` updates ONLY the metastore reference** — no files, no transaction log (Q1)
- ⭐⭐ **NO cross-task transaction in a job** — a failed task doesn't roll back siblings (Q9)

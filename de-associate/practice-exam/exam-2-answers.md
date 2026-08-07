# Practice Exam 2 — Answer Key

**Score:** ___ / 45 &nbsp;&nbsp;·&nbsp;&nbsp; **Pass guide:** 32+ (71%) borderline · 36+ (80%) ready

---

## Quick answer key

| Q | A | Q | A | Q | A | Q | A | Q | A |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **B** | 10 | **B** | 19 | **C** | 28 | **C** | 37 | **A** |
| 2 | **B** | 11 | **B** | 20 | **B** | 29 | **B** | 38 | **B** |
| 3 | **B** | 12 | **B** | 21 | **C** | 30 | **C** | 39 | **B** |
| 4 | **A** | 13 | **B** | 22 | **B** | 31 | **A** | 40 | **B** |
| 5 | **B** | 14 | **C** | 23 | **B** | 32 | **B** | 41 | **B** |
| 6 | **B** | 15 | **B** | 24 | **B** | 33 | **B** | 42 | **C** |
| 7 | **B** | 16 | **B** | 25 | **C** | 34 | **B** | 43 | **B** |
| 8 | **B** | 17 | **B** | 26 | **B** | 35 | **C** | 44 | **B** |
| 9 | **A** | 18 | **B** | 27 | **B** | 36 | **B** | 45 | **B** |

## Per-domain scoring

| Domain | Questions | Your score |
|---|---|---|
| 1 · Platform (6%) | 1, 2, 3 | ___ / 3 |
| 2 · Ingestion (21%) | 4–13 | ___ / 10 |
| 3 · Transformation (22%) | 14–23 | ___ / 10 |
| 4 · Lakeflow Jobs (16%) | 24–30 | ___ / 7 |
| 5 · CI/CD (10%) | 31–34 | ___ / 4 |
| 6 · Troubleshooting (10%) | 35–39 | ___ / 5 |
| 7 · Governance (15%) | 40–45 | ___ / 6 |

---

## Explanations

### Q1 — B · *Domain 1* **[OFFICIAL SAMPLE QUESTION]**
Map each requirement: **"reliable rollbacks"** → Delta **time travel**; **"audit trails for compliance"** → the **transaction log** plus Unity Catalog **auditing/lineage**; **"single source of truth for AI and BI"** → the lakehouse premise, governed by **Unity Catalog**.

- **A** — manual file versioning provides no ACID guarantees or real rollback.
- **C** — object storage alone has no transactions, versioning, or governance.
- **D** — in-memory DataFrames are ephemeral; they can't provide audit trails.

→ [`../01-platform/03-delta-lake.md`](../01-platform/03-delta-lake.md)

---

### Q2 — B · *Domain 1*
**Jobs compute** is created when the job starts and **terminated when it ends**, at a **lower DBU rate than all-purpose**. Running production work on all-purpose compute is the classic anti-pattern.

- **A** — Photon may speed things up but **changes the DBU rate**; it doesn't address the wrong compute type.
- **C** — pools reduce **startup time**, not the DBU rate, and idle instances still incur cloud charges.
- **D** — a longer timeout means **more** idle cost.

→ [`../01-platform/05-compute-types.md`](../01-platform/05-compute-types.md)

---

### Q3 — B · *Domain 1*
"Databricks does **not charge DBUs** while instances are idle in the pool." But "**instance provider billing does apply**" — you still pay AWS for the underlying VMs.

⭐ **A is the classic distractor**: pools are DBU-free while idle, not cost-free.

→ [`../01-platform/07-compute-config.md`](../01-platform/07-compute-config.md)

---

### Q4 — A · *Domain 2* **[OFFICIAL SAMPLE QUESTION]**
Databricks audit logs are delivered as **JSON**, with typical event logging **under 15 minutes** after delivery begins, and **new deliveries can overwrite existing files**.

The overwrite behavior matters for the engineer's stated concern: since files can be overwritten, an Auto Loader pipeline tracking files **by path** would not reprocess them unless `cloudFiles.allowOverwrites` is enabled.

- **B**, **C**, **D** each get the format, latency, or overwrite behavior wrong.

→ [`../02-ingestion/01-ingestion-patterns.md`](../02-ingestion/01-ingestion-patterns.md) · [`../02-ingestion/02-auto-loader.md`](../02-ingestion/02-auto-loader.md)

---

### Q5 — B · *Domain 2*
**`addNewColumnsWithTypeWidening`** adds new columns **and widens compatible types** (e.g. `int` → `long`).

- **A** adds columns but fails on type changes.
- **C** never evolves the schema at all.
- **D** fails permanently on any new column.

→ [`../02-ingestion/03-schema-evolution.md`](../02-ingestion/03-schema-evolution.md)

---

### Q6 — B · *Domain 2*
"If the source directory is empty, Auto Loader **requires you to provide a schema** as there is no data to perform inference."

→ [`../02-ingestion/03-schema-evolution.md`](../02-ingestion/03-schema-evolution.md)

---

### Q7 — B · *Domain 2*
Auto Loader samples "the first **50 GB or 1000 files** that it discovers, **whichever limit is crossed first**" (the FAQ phrases it as the most recent by file modification time).

→ [`../02-ingestion/03-schema-evolution.md`](../02-ingestion/03-schema-evolution.md)

---

### Q8 — B · *Domain 2*
On AWS, Auto Loader uses **SNS** as the notification service and **SQS** as the queue service (limit 100 per bucket). GCS uses **Pub/Sub** for both; Azure uses **Event Grid + Queue Storage**.

→ [`../02-ingestion/04-file-detection-modes.md`](../02-ingestion/04-file-detection-modes.md)

---

### Q9 — A · *Domain 2*
`multiLine` and `mergeSchema` in **`FORMAT_OPTIONS`** control **parsing and schema inference**; `mergeSchema` in **`COPY_OPTIONS`** enables **schema inference for a schemaless target table**. The docs' own example uses exactly this combination.

- **B** — `force` overrides idempotency; unrelated.
- **C** — not the correct option name or clause.
- **D** — multi-line JSON is **not** handled by default.

→ [`../02-ingestion/05-copy-into.md`](../02-ingestion/05-copy-into.md)

---

### Q10 — B · *Domain 2*
The objective itself describes this: use REST clients in notebooks to "land data into cloud storage or directly into Unity Catalog–governed tables, **usually orchestrated and scheduled with Lakeflow Jobs**." Landing raw then ingesting incrementally with Auto Loader gives you exactly-once semantics and schema evolution on top.

- **A** — far more work than needed.
- **C** — ⚠️ **Lakehouse Federation was removed from the exam**, and it doesn't query arbitrary REST APIs anyway.
- **D** — `COPY INTO` reads cloud storage paths, not API endpoints.

→ [`../02-ingestion/08-jdbc-rest.md`](../02-ingestion/08-jdbc-rest.md)

---

### Q11 — B · *Domain 2*
**Managed connectors are fully supported by Databricks; community connectors are built and maintained by the community.** Databricks recommends starting with the most managed layer.

→ [`../02-ingestion/07-lakeflow-connect.md`](../02-ingestion/07-lakeflow-connect.md)

---

### Q12 — B · *Domain 2*
⭐ Same concept, **opposite defaults**: `read_files` defaults **`inferColumnTypes` to `true`**, while Auto Loader's **`cloudFiles.inferColumnTypes` defaults to `false`** (so JSON/CSV/XML columns arrive as STRING).

→ [`../02-ingestion/06-streaming-tables.md`](../02-ingestion/06-streaming-tables.md)

---

### Q13 — B · *Domain 2 / 3*
**`VARIANT`** (DBR 15.3+) provides "an optimized encoding that **outperforms JSON strings for reads and writes**" and is Databricks' recommendation for most semi-structured JSON.

- **A** — JSON strings give the **worst read performance**; the whole string is parsed on every query.
- **C** — maps suit ~500 fields but **statistics cannot be collected** on them.
- **D** — not a table strategy at all.

→ [`../02-ingestion/09-semi-structured.md`](../02-ingestion/09-semi-structured.md)

---

### Q14 — C · *Domain 3*
**LEFT ANTI JOIN** returns "the values from the left table reference that have **no match** with the right table reference."

- **A** — returns all left rows, matched or not, with NULLs.
- **B** — LEFT SEMI returns left rows that **do** match.
- **D** — returns everything from both sides.

→ [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

---

### Q15 — B · *Domain 3*
"**Omitting join criteria converts any join type into a CROSS JOIN behavior**" — a Cartesian product. This is the classic cause of a job that suddenly runs for hours with an exploding row count.

→ [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

---

### Q16 — B · *Domain 3*
Passing a **list of column names** (`on=["k1","k2"]`) **deduplicates the join columns** in the output. An explicit boolean condition (**A**) keeps **both** copies, which causes ambiguous-column errors downstream.

→ [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

---

### Q17 — B · *Domain 3*
`split()` returns an **ARRAY**; `.getItem(0)` (or `[0]`) retrieves the first element, since **array subscripts are 0-based**.

- **C** — `element_at()` is **1-based**, so index 0 is invalid.
- **A** — `substring` extracts characters, not split components.
- **D** — `explode` creates rows, not a column value.

→ [`../03-transformation/04-columns-rows-arrays.md`](../03-transformation/04-columns-rows-arrays.md)

---

### Q18 — B · *Domain 3*
Exploding a **map** produces **two columns, `key` and `value`**, one row per pair. Exploding an **array** produces one column named `col`.

→ [`../03-transformation/04-columns-rows-arrays.md`](../03-transformation/04-columns-rows-arrays.md)

---

### Q19 — C · *Domain 3*
A **streaming table** refresh "only evaluates new rows that have arrived after the last update, and **appends only the new data**."

- **B** — a materialized view refreshes incrementally but **recomputes changed results** rather than purely appending new rows.
- **A**, **D** — views store nothing.

→ [`../03-transformation/07-gold-layer-objects.md`](../03-transformation/07-gold-layer-objects.md)

---

### Q20 — B · *Domain 3*
Streaming table refreshes are **incremental** and don't recalculate existing data — "removing filters won't reprocess previously filtered rows." A **`FULL` refresh** recomputes from all source data.

→ [`../03-transformation/07-gold-layer-objects.md`](../03-transformation/07-gold-layer-objects.md)

---

### Q21 — C · *Domain 3*
**`@dp.expect_or_fail`** (SQL: `ON VIOLATION FAIL UPDATE`) **halts the pipeline and rolls back the transaction**.

- **A** — warns only; **invalid records are still written**.
- **B** — drops the bad rows but the pipeline continues.
- **D** — `expect_all` groups multiple expectations at the default *warn* level.

→ [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

---

### Q22 — B · *Domain 3*
A `CHECK` constraint can use "any SQL functions in Spark that always return the same result given the same arguments" — **except user-defined functions, aggregate functions, window functions, and functions returning multiple rows**.

→ [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

---

### Q23 — B · *Domain 3*
**`spark.default.parallelism`** applies to the **RDD API**. DataFrame and SQL shuffles use **`spark.sql.shuffle.partitions`** — which is what actually matters on Databricks, since RDDs aren't even supported on serverless or Standard access mode.

→ [`../03-transformation/06-tuning-parameters.md`](../03-transformation/06-tuning-parameters.md)

---

### Q24 — B · *Domain 4*
"By default, **only a single run of a job can be active at a time**," and "**runs are skipped when they exceed the configured max concurrency**." Queueing (enabled by default for UI-created jobs, up to 48 hours) prevents silent loss.

→ [`../04-lakeflow-jobs/01-jobs-concepts.md`](../04-lakeflow-jobs/01-jobs-concepts.md)

---

### Q25 — C · *Domain 4*
The **Run Job** task calls another job as a task, enabling modular, reusable job composition and parent/child hierarchies.

→ [`../04-lakeflow-jobs/02-task-types.md`](../04-lakeflow-jobs/02-task-types.md)

---

### Q26 — B · *Domain 4*
The **If/else condition task** adds branching by "executing job segments based on **boolean expression results**" — here referencing a task value like `{{tasks.count_rows.values.row_count}} > 0`.

- **A** — ⭐ `Run if` reacts to task **status**, not data values. That's the distinction.
- **C** — looping, not branching.
- **D** — failure handling.

→ [`../04-lakeflow-jobs/04-control-flow.md`](../04-lakeflow-jobs/04-control-flow.md)

---

### Q27 — B · *Domain 4*
"**Syntax errors … are silently ignored and treated as literal strings.**" The task receives the literal `{{tasks.count_rows.value.row_count}}` text. (A *known namespace with an invalid key*, e.g. `{{job.notebook_url}}`, does raise an error — but a malformed path does not.)

⭐ If a scenario describes a parameter arriving as literal text, this is the cause.

→ [`../04-lakeflow-jobs/07-parameters.md`](../04-lakeflow-jobs/07-parameters.md)

---

### Q28 — C · *Domain 4 / 6*
**Matrix view** presents "historical run data organized by task, with **color-coded status indicators** (green for success, red for failure)" — ideal for spotting a consistently failing task.

- **A** — graph view shows dependencies within one run.
- **B** — timeline shows duration and overlap within one run.
- **D** — the runs list only filters within 48 hours and isn't per-task.

→ [`../06-troubleshooting/01-jobs-monitoring.md`](../06-troubleshooting/01-jobs-monitoring.md)

---

### Q29 — B · *Domain 4*
**Cooldown** "limits the job to **at most one run per this interval**" — e.g. 900 seconds = 15 minutes.

- **A** — debouncing waits for file arrivals to stop; it doesn't cap the rate.
- **C** — an Auto Loader option, not a trigger setting.
- **D** — a schedule ignores whether files actually arrived.

→ [`../04-lakeflow-jobs/05-triggers-schedules.md`](../04-lakeflow-jobs/05-triggers-schedules.md)

---

### Q30 — C · *Domain 4*
Databricks "retains run history for **60 days** for both jobs and pipelines." ⚠️ Don't confuse this with the **48-hour** window used by the runs-list filters and status graph.

→ [`../04-lakeflow-jobs/08-monitoring-repair.md`](../04-lakeflow-jobs/08-monitoring-repair.md)

---

### Q31 — A · *Domain 5*
Development mode "accepts `--cluster-id <cluster-id>` to override existing cluster configurations during deployment." In production mode, "cluster definitions **cannot** be overridden during deployment."

⭐ A clean, enumerable asymmetry — good exam material.

→ [`../05-cicd/05-targets-modes.md`](../05-cicd/05-targets-modes.md)

---

### Q32 — B · *Domain 5*
**`bundle generate`** creates bundle configuration **from existing workspace resources**; **`bundle deployment bind`** links the bundle-defined resource to the existing one, "**preserving existing data** while bringing resources under bundle management."

- **C** — `destroy` would delete the job entirely.

→ [`../05-cicd/06-cli-commands.md`](../05-cicd/06-cli-commands.md)

---

### Q33 — B · *Domain 5*
**`--force`** overrides Git branch validation in production mode.

- **A** — skips interactive confirmations.
- **C** — forces stale lock acquisition.
- **D** — deploys specific resources (and is "not recommended for production").

→ [`../05-cicd/06-cli-commands.md`](../05-cicd/06-cli-commands.md)

---

### Q34 — B · *Domain 5*
"To modify a public remote repository **or to work with private repositories**, configure Git credentials with **Write** permissions."

→ [`../05-cicd/01-git-folders.md`](../05-cicd/01-git-folders.md)

---

### Q35 — C · *Domain 6* **[OFFICIAL SAMPLE QUESTION]**
⚠️ **Note the legacy terminology.** "High Concurrency" is the **old name for what is now Standard access mode**; the modern equivalent for this scenario is a **serverless SQL warehouse**. The keyed answer uses the legacy term.

Why the others fail:
- **A** — job clusters are for **scheduled ETL**, not interactive ad hoc queries, and don't stay warm.
- **B** — a **fixed** worker count can't manage cost across varying demand.
- **D** — single-node can't support **multiple simultaneous users**.

⭐ **Exam tactic:** match the **described characteristics** (multi-user isolation + autoscaling), not the label that looks most modern.

→ [`../01-platform/10-choosing-compute.md`](../01-platform/10-choosing-compute.md)

---

### Q36 — B · *Domain 6*
Defaults: **`skewedPartitionThresholdInBytes` = 256 MB** and **`skewedPartitionFactor` = 5**. **Both** conditions must hold.

→ [`../06-troubleshooting/03-skew-shuffle-spill.md`](../06-troubleshooting/03-skew-shuffle-spill.md)

---

### Q37 — A · *Domain 6*
Predictive optimization "automatically runs **`OPTIMIZE`, `VACUUM`, and `ANALYZE`**."

- **B** — ⚠️ **`OPTIMIZE` does not run `ZORDER`** under predictive optimization.

→ [`../06-troubleshooting/05-predictive-optimization.md`](../06-troubleshooting/05-predictive-optimization.md)

---

### Q38 — B · *Domain 6 / 7*
Predictive optimization applies to **Unity Catalog managed tables only** (Delta and Iceberg). It "does **not** apply to external tables" or OpenSharing recipient tables.

⭐ A strong practical argument for managed tables — external tables get no automatic maintenance.

→ [`../06-troubleshooting/05-predictive-optimization.md`](../06-troubleshooting/05-predictive-optimization.md)

---

### Q39 — B · *Domain 6*
A **`GLOBAL_INIT_SCRIPT_FAILURE`** — an admin-configured global init script runs on **every** cluster, so a failure there breaks all of them at once. A cluster-scoped script failure affects only that cluster.

→ [`../06-troubleshooting/06-cluster-diagnostics.md`](../06-troubleshooting/06-cluster-diagnostics.md)

---

### Q40 — B · *Domain 7*
"Databricks retains the data in your Unity Catalog external location for **14 days** to allow rollback," via `ALTER TABLE ... UNSET MANAGED`. After that, with predictive optimization enabled, the data is automatically deleted.

⚠️ Don't confuse this with the **7-day** (configurable 7–30) recovery period for **dropped managed tables**.

→ [`../07-governance/02-table-operations.md`](../07-governance/02-table-operations.md)

---

### Q41 — B · *Domain 7*
The docs state DENY "applies **exclusively to the `hive_metastore` catalog** and its objects. It is **not supported by Unity Catalog**."

- **A** — in UC you use `REVOKE`.
- **C** — ⭐ you undo a `DENY` with **`REVOKE`**, not `GRANT`; denial takes precedence over any grant.
- **D** — DENY **cascades** from catalog to schema to object.

⚠️ The exam objective names DENY, so know both its semantics *and* this scope limit.

→ [`../07-governance/05-grant-revoke-deny.md`](../07-governance/05-grant-revoke-deny.md)

---

### Q42 — C · *Domain 7*
Service principals are referenced by their **`applicationId`**. Users are referenced by **email**, groups by **name** (backticks for special characters).

→ [`../07-governance/05-grant-revoke-deny.md`](../07-governance/05-grant-revoke-deny.md)

---

### Q43 — B · *Domain 7*
**`BROWSE`** enables "discovering objects and viewing metadata **without `USE CATALOG`/`USE SCHEMA`**" — and without data access. Databricks recommends granting it to "All account users" at catalog level.

→ [`../07-governance/04-privileges.md`](../07-governance/04-privileges.md)

---

### Q44 — B · *Domain 7*
With **ANSI mode disabled, uncastable values silently convert to `NULL`**, so a security filter can **return incorrect result sets without any error**. The docs strongly recommend enabling **`spark.sql.ansi.enabled = true`** to surface these immediately.

⭐ A silently-wrong security filter is far worse than a loud failure.

→ [`../07-governance/06-row-column-security.md`](../07-governance/06-row-column-security.md)

---

### Q45 — B · *Domain 7*
Privileges **inherit downward**: granting at a container level "automatically applies to **current and future** child objects." Granting `SELECT` on a schema grants it on all tables in that schema, including ones created later.

→ [`../07-governance/03-security-hierarchy.md`](../07-governance/03-security-hierarchy.md)

---

## Next steps

1. Log every miss in [`WRONG-ANSWER-LOG.md`](WRONG-ANSWER-LOG.md) **with its domain**.
2. Compare your per-domain scores across both exams — a domain weak in *both* is your real gap.
3. Reread the linked topic files, then retake the relevant `SELF-CHECK.md`.

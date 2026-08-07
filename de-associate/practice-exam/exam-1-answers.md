# Practice Exam 1 — Answer Key

**Score:** ___ / 45 &nbsp;&nbsp;·&nbsp;&nbsp; **Pass guide:** 32+ (71%) borderline · 36+ (80%) ready

---

## Quick answer key

| Q | A | Q | A | Q | A | Q | A | Q | A |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **B** | 10 | **B** | 19 | **B** | 28 | **B** | 37 | **B** |
| 2 | **C** | 11 | **B** | 20 | **B** | 29 | **B** | 38 | **B** |
| 3 | **B** | 12 | **B** | 21 | **B** | 30 | **B** | 39 | **C** |
| 4 | **C** | 13 | **B** | 22 | **B** | 31 | **B** | 40 | **C** |
| 5 | **B** | 14 | **B** | 23 | **B** | 32 | **C** | 41 | **B** |
| 6 | **B** | 15 | **C** | 24 | **C** | 33 | **B** | 42 | **A** |
| 7 | **B** | 16 | **C** | 25 | **C** | 34 | **D** | 43 | **B** |
| 8 | **B** | 17 | **B** | 26 | **B** | 35 | **B** | 44 | **C** |
| 9 | **B** | 18 | **B** | 27 | **B** | 36 | **B** | 45 | **B** |

## Per-domain scoring

| Domain | Questions | Your score |
|---|---|---|
| 1 · Platform (6%) | 1, 2, 3 | ___ / 3 |
| 2 · Ingestion (21%) | 4–12 | ___ / 9 |
| 3 · Transformation (22%) | 13–22, 23 | ___ / 10 |
| 4 · Lakeflow Jobs (16%) | 24–30 | ___ / 7 |
| 5 · CI/CD (10%) | 31–35 | ___ / 5 |
| 6 · Troubleshooting (10%) | 36–39 | ___ / 4 |
| 7 · Governance (15%) | 40–45 | ___ / 7 |

---

## Explanations

### Q1 — B · *Domain 1*
**The classic compute plane runs in the customer's own AWS account, inside the workspace's virtual network.** This gives "natural isolation because it runs in each customer's own AWS account."

- **A** describes the **serverless** compute plane (Databricks account, same region as workspace).
- **C** confuses compute with control plane — the control plane holds the web app, scheduler, and metadata.
- **D** is not how either plane works.

→ [`../01-platform/01-architecture.md`](../01-platform/01-architecture.md)

---

### Q2 — C · *Domain 1*
**Dedicated access mode** is required for **RDD APIs, GPUs, R, and privileged machine access**.

- **A** — serverless supports neither R nor RDD APIs.
- **B** — Standard access mode does **not support R**, and Lakeguard's Spark Connect decoupling blocks RDD access.
- **D** — SQL warehouses run SQL only.

⭐ **Reflex:** "R" or "RDD" in a scenario → **Dedicated**.

→ [`../01-platform/06-access-modes.md`](../01-platform/06-access-modes.md)

---

### Q3 — B · *Domain 1*
Delta Lake uses **optimistic concurrency control rather than locking**, which eliminates deadlock potential entirely. Writes proceed as **read → write → validate and commit**.

- **A** — Delta is optimistic, not pessimistic.
- **C** — writes are not serialized through the driver.
- **D** — there is no `LOCK TABLE` requirement.

→ [`../01-platform/03-delta-lake.md`](../01-platform/03-delta-lake.md)

---

### Q4 — C · *Domain 2*
The default is **`addNewColumns`** (when no schema is provided). The new column is added to the schema location, the **stream fails with `UnknownFieldException`**, and a **restart resumes with the evolved schema**. The failure is by design — in production a job retry policy makes the restart automatic.

- **A** describes `none`.
- **B** is what people *expect* to happen, but the stream does fail first.
- **D** describes `failOnNewColumns`.

⭐ This is the single most counter-intuitive Auto Loader behavior.

→ [`../02-ingestion/03-schema-evolution.md`](../02-ingestion/03-schema-evolution.md)

---

### Q5 — B · *Domain 2*
**`_rescued_data`** captures **missing columns, type mismatches, and case mismatches** as JSON, along with the source file path — so nothing is silently dropped.

- **A** — `_metadata` carries file information (path, name, size, modification time), not rescued values.
- **C** — schema hints override inferred types; they don't capture unmatched data.
- **D** — `MSCK REPAIR TABLE` syncs external table metadata.

→ [`../02-ingestion/03-schema-evolution.md`](../02-ingestion/03-schema-evolution.md)

---

### Q6 — B · *Domain 2*
**File notification mode** subscribes to cloud events (SNS + SQS on AWS) instead of continuously listing the directory. Databricks recommends it "for most workloads," precisely because "directory listing mode continuously lists the entire directory and **can significantly increase `LIST` API costs**."

- **A** is backwards.
- **C** changes batch sizing, not the discovery mechanism driving LIST calls.
- **D** — `COPY INTO` suits thousands of files, not millions, and still lists the source.

→ [`../02-ingestion/04-file-detection-modes.md`](../02-ingestion/04-file-detection-modes.md)

---

### Q7 — B · *Domain 2*
`COPY INTO` provides **exactly-once (idempotent) file processing by default** — "files in the source location that have already been loaded are skipped on subsequent runs."

- **A** happens only with `COPY_OPTIONS ('force' = 'true')`.
- **C** — no error is raised.
- **D** describes Auto Loader's `allowOverwrites = true` behavior, not `COPY INTO`'s default.

→ [`../02-ingestion/05-copy-into.md`](../02-ingestion/05-copy-into.md)

---

### Q8 — B · *Domain 2*
The **ingestion gateway runs on classic compute** and must run **continuously** to capture changes before change logs are truncated in the source. The **ingestion pipeline runs on serverless compute**, moving data from staging into destination tables.

- **A** describes **SaaS** connectors, which have no gateway.
- **C** and **D** invert or misstate the split.

⭐ Gateway = classic, pipeline = serverless. Staging is a UC volume purged after 30 days.

→ [`../02-ingestion/07-lakeflow-connect.md`](../02-ingestion/07-lakeflow-connect.md)

---

### Q9 — B · *Domain 2*
Databricks recommends that "**SQL users use streaming tables**" for "a more scalable and robust file ingestion experience." `STREAM read_files(...)` **leverages Auto Loader** under the hood.

- **A** — `COPY INTO` is fine for simple, modest-volume loads but is explicitly not the scale recommendation.
- **C** works but isn't SQL.
- **D** — JDBC is for databases, not cloud files.

⚠️ This changed in the 2026 revision — older material names `COPY INTO` here.

→ [`../02-ingestion/06-streaming-tables.md`](../02-ingestion/06-streaming-tables.md)

---

### Q10 — B · *Domain 2*
On serverless, only **`Trigger.AvailableNow()`** and the deprecated `Trigger.Once()` are supported. **`Trigger.ProcessingTime(interval)`** and **`Trigger.Continuous(interval)`** are **not**.

- **A** — streaming works, just not with those triggers.
- **C** — Auto Loader runs fine on serverless.
- **D** is invented.

→ [`../01-platform/08-serverless-limitations.md`](../01-platform/08-serverless-limitations.md)

---

### Q11 — B · *Domain 2*
Managed **SaaS connectors** handle "authentication, incremental reads, schema evolution, and automated retries" for each source. Salesforce is among the 31+ supported sources. The governing principle: **start with the most managed layer**.

- **A**, **C**, **D** all require you to build what the managed connector already provides.

→ [`../02-ingestion/07-lakeflow-connect.md`](../02-ingestion/07-lakeflow-connect.md) · [`../02-ingestion/10-choosing-ingestion.md`](../02-ingestion/10-choosing-ingestion.md)

---

### Q12 — B · *Domain 2 / 4*
**Debouncing** "waits this long after the most recent file arrives before starting a run, and **each new arrival resets the timer**" — exactly the one-run-per-burst behavior.

- **A** — cooldown caps the **rate** ("at most one run per interval") but doesn't wait for a burst to finish.
- **C** — an Auto Loader option, not a trigger setting.
- **D** — the table-update-trigger equivalent of cooldown.

→ [`../04-lakeflow-jobs/05-triggers-schedules.md`](../04-lakeflow-jobs/05-triggers-schedules.md)

---

### Q13 — B · *Domain 3*
⭐ **PySpark's `union()` keeps duplicates** — it behaves like SQL's `UNION ALL`. To deduplicate: `df_a.union(df_b).distinct()`.

- **A** describes **SQL's `UNION`**, which *does* remove duplicates. This mismatch is the trap.
- **C** — `union()` matches by **position**, not name, and won't error on differing order (that's what `unionByName()` is for).
- **D** describes an intersection.

→ [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

---

### Q14 — B · *Domain 3*
**`explode()` produces no rows when the collection is NULL** — the row vanishes. **`explode_outer()`** emits one row with NULL instead.

- **A** — `posexplode()` adds a position index but has the same NULL behavior.
- **C**, **D** are unrelated array functions.

→ [`../03-transformation/04-columns-rows-arrays.md`](../03-transformation/04-columns-rows-arrays.md)

---

### Q15 — C · *Domain 3*
Only the **window function approach guarantees which row survives**. `dropDuplicates` removes duplicates but **which row is kept is not deterministic**.

- **A** — `distinct()` compares **all** columns and can't take a subset.
- **B** — deduplicates by `order_id` but you can't control which row wins.
- **D** — including `updated_at` in the subset means different timestamps are treated as distinct rows, so nothing is deduplicated.

→ [`../03-transformation/05-dedup-aggregation.md`](../03-transformation/05-dedup-aggregation.md)

---

### Q16 — C · *Domain 3*
**`approx_count_distinct`** uses HyperLogLog — far faster and less memory-hungry than exact distinct counting on high-cardinality columns, trading exactness for speed (default `rsd` ~5%).

- **A** — counts non-null values, not distinct ones.
- **B** — exact but requires an expensive shuffle.
- **D** — materializes every distinct value into an array; far worse.

⭐ The exam objective names this function explicitly.

→ [`../03-transformation/05-dedup-aggregation.md`](../03-transformation/05-dedup-aggregation.md)

---

### Q17 — B · *Domain 3*
**`summary()`** returns count, mean, stddev, min, **25%, 50%, 75%**, max — and accepts custom statistics.

- **A** — `describe()` returns count, mean, stddev, min, max only, **no percentiles**. That's the entire distinction.

→ [`../03-transformation/05-dedup-aggregation.md`](../03-transformation/05-dedup-aggregation.md)

---

### Q18 — B · *Domain 3*
A **materialized view** physically stores query results and refreshes incrementally, so "queries against it can run much faster than against regular views." Ideal for BI dashboards needing minimal latency.

- **A** — a standard view recomputes on **every query**; slowest option.
- **C** — streaming tables suit incremental append-only ingestion, not repeated aggregation queries.
- **D** — session-scoped; not shareable with a dashboard.

→ [`../03-transformation/07-gold-layer-objects.md`](../03-transformation/07-gold-layer-objects.md)

---

### Q19 — B · *Domain 3*
Creation and refresh "automatically generate serverless pipelines," billed as **serverless Lakeflow pipelines DBUs**, **independent of your SQL warehouse**. The warehouse only coordinates; **cost scales with data volume, not warehouse size**.

→ [`../03-transformation/07-gold-layer-objects.md`](../03-transformation/07-gold-layer-objects.md)

---

### Q20 — B · *Domain 3*
⭐ The default action (**warn**, via `@dp.expect` / `EXPECT`) **writes invalid records to the target** and only tracks metrics. To exclude them, use **`@dp.expect_or_drop`** / `ON VIOLATION DROP ROW`.

- **A** — the syntax is correct.
- **C** — expectations do apply to materialized views (and streaming tables and temporary views).
- **D** — evaluation order isn't the issue.

→ [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

---

### Q21 — B · *Domain 3*
Only **`NOT NULL` and `CHECK`** constraints are **enforced** on Databricks.

- **A**, **C**, **D** — `PRIMARY KEY`, `UNIQUE`, and `FOREIGN KEY` are **informational only**; they do **not** prevent bad data. They exist for documentation and query optimization.

⭐ A frequently tested distinction.

→ [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

---

### Q22 — B · *Domain 3*
A **broadcast join** ships a copy of the small table to every executor, so **the large side never shuffles**.

- **A** — more partitions helps spill, not shuffle volume.
- **C** — a cross join is a Cartesian product; catastrophic here.
- **D** — setting the threshold to `-1` **disables** broadcasting, the opposite of what's wanted.

→ [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

---

### Q23 — B · *Domain 3*
**`spark.sql.shuffle.partitions`** (default **200**, `auto` on Databricks) controls shuffle output partitions for **DataFrame and SQL** operations.

- **A** — `spark.default.parallelism` applies to the **RDD API**. That's the distinction being tested.

→ [`../03-transformation/06-tuning-parameters.md`](../03-transformation/06-tuning-parameters.md)

---

### Q24 — C · *Domain 4*
**All done** runs the task "after all its dependencies have run, **regardless of the status** of the dependent runs" — the standard always-run cleanup/notification pattern.

- **A** — the default; skips on failure.
- **B** — runs *only* on failure.
- **D** — requires no failures and at least one dependency actually run.

→ [`../04-lakeflow-jobs/03-dependencies-dag.md`](../04-lakeflow-jobs/03-dependencies-dag.md)

---

### Q25 — C · *Domain 4*
Unmet **failure-path** conditions (**At least one failed**, **All failed**) mark the task **`Excluded`** — meaning "not applicable," not a failure.

- **B** — `Upstream failed` results from unmet **success-path** conditions (All succeeded, At least one succeeded, None failed).

⭐ The asymmetry between `Excluded` and `Upstream failed` is highly testable. Note that `Excluded` also **cascades** downstream.

→ [`../04-lakeflow-jobs/03-dependencies-dag.md`](../04-lakeflow-jobs/03-dependencies-dag.md)

---

### Q26 — B · *Domain 4*
**`For each` defaults to concurrency = 1 (sequential).** Parallelism must be configured explicitly.

- **A** — parallelism is supported, just not by default.
- **C**, **D** are not the cause.

→ [`../04-lakeflow-jobs/04-control-flow.md`](../04-lakeflow-jobs/04-control-flow.md)

---

### Q27 — B · *Domain 4*
A **table update trigger with the "all tables" condition** fires only when **all** monitored tables have updated — and lets the job run "without knowledge of the processes that update a table." Max 10 tables per trigger, so five is fine.

- **A** — a schedule guesses at timing and runs on stale data when upstream is late.
- **C** — file arrival monitors storage locations, not table updates.
- **D** — continuous keeps the job always running.

⭐ This is objective 4's "pipeline dependencies" case exactly.

→ [`../04-lakeflow-jobs/06-choosing-triggers.md`](../04-lakeflow-jobs/06-choosing-triggers.md)

---

### Q28 — B · *Domain 4*
**Only new files trigger runs; overwriting an existing file does not.**

- **A** — volumes *are* supported (volume or external location).
- **C** — cooldown would delay, not prevent entirely.
- **D** — file arrival triggers **are** recursive.

⭐ The most likely hidden disqualifier in a trigger scenario.

→ [`../04-lakeflow-jobs/05-triggers-schedules.md`](../04-lakeflow-jobs/05-triggers-schedules.md)

---

### Q29 — B · *Domain 4*
A **repair run** reruns "only the subset of unsuccessful tasks and any dependent tasks" — **successful tasks are not rerun**.

- **A** — "Run now" starts the whole job from scratch.
- **C** — retries are automatic and immediate; they don't wait for a human fix.
- **D** — unnecessary.

⚠️ Repair reruns tasks **from the beginning**, so tasks should be idempotent (overwrite/merge, not append).

→ [`../04-lakeflow-jobs/08-monitoring-repair.md`](../04-lakeflow-jobs/08-monitoring-repair.md)

---

### Q30 — B · *Domain 4*
Job success is determined by the outcome of the job's **leaf tasks** (those with no downstream dependencies). So a job can report success overall while an intermediate task failed.

→ [`../04-lakeflow-jobs/08-monitoring-repair.md`](../04-lakeflow-jobs/08-monitoring-repair.md)

---

### Q31 — B · *Domain 5*
In **`mode: development`**, "all job schedules and triggers **pause automatically**." Individual jobs can be unpaused with `schedule.pause_status: UNPAUSED`.

Dev mode also prefixes resources with `[dev <user>]`, tags them `dev`, allows concurrent runs, and disables the deployment lock — all designed so dev deployments can't collide or fire unexpectedly.

→ [`../05-cicd/05-targets-modes.md`](../05-cicd/05-targets-modes.md)

---

### Q32 — C · *Domain 5*
Precedence, highest first: **`--var` CLI flag → `BUNDLE_VAR_` env var → `variable-overrides.json` → per-target → default.**

→ [`../05-cicd/04-variables-overrides.md`](../05-cicd/04-variables-overrides.md)

---

### Q33 — B · *Domain 5*
**`--auto-approve`** skips interactive confirmations — required in CI, where nothing can answer a prompt.

- **A** would hang on the confirmation prompt.
- **C** — `run` executes a resource, it doesn't deploy.
- **D** — `sync` copies files; `--watch` is for interactive development.

→ [`../05-cicd/06-cli-commands.md`](../05-cicd/06-cli-commands.md)

---

### Q34 — D · *Domain 5* **[OFFICIAL SAMPLE QUESTION]**
**Bundles (DABs)** define resources *and* code assets as versioned source files and promote them across environments via CI/CD.

- **A** — models version ML models, not pipeline infrastructure.
- **B** — wheels version **code artifacts** but not the job/pipeline definitions.
- **C** — **notebook revision history is not source control**; no branching, review, or environment promotion.

⭐ The pattern: every distractor versions *something*, but only bundles version **the resource definitions themselves**.

→ [`../05-cicd/02-bundles-intro.md`](../05-cicd/02-bundles-intro.md)

---

### Q35 — B · *Domain 5*
Databricks states that "**only one user performs Git operations on each Git folder**." Each team member should have **their own Git folder**, working in **separate development branches**.

The reason: switching branches changes the files underneath everyone sharing the folder.

→ [`../05-cicd/01-git-folders.md`](../05-cicd/01-git-folders.md)

---

### Q36 — B · *Domain 6* **[OFFICIAL SAMPLE QUESTION]**
Max shuffle read (5 GB) vastly exceeding median (400 MB), plus one task at 10 minutes against 30 seconds, is textbook **data skew**. **AQE with skew join handling is on by default** and splits oversized partitions at runtime.

- **A** — ⭐ **more executors don't help**: the bottleneck is *one task*, which still runs on *one core*. You'd add idle capacity.
- **C** — ⭐ **backwards**: fewer partitions makes each bigger, worsening skew and spill.
- **D** — ⭐ **right technique, wrong first move**: salting works, but AQE already does this automatically. Verify the built-in feature before hand-rolling.

→ [`../06-troubleshooting/03-skew-shuffle-spill.md`](../06-troubleshooting/03-skew-shuffle-spill.md)

---

### Q37 — B · *Domain 6*
Spill means partitions **didn't fit in executor memory**. **More partitions = smaller partitions**, each of which fits.

- **A** — ⭐ exactly backwards, and the same trap as Q36's distractor C.
- **C** — AQE helps; disabling it hurts.
- **D** — broadcast thresholds are unrelated to spill.

→ [`../06-troubleshooting/03-skew-shuffle-spill.md`](../06-troubleshooting/03-skew-shuffle-spill.md)

---

### Q38 — B · *Domain 6*
**Liquid clustering** is recommended for exactly this profile: **high-cardinality filter columns, fast-growing tables, partition keys too granular, and changing access patterns**. Critically, **clustering keys can be redefined without rewriting data**.

- **A** — Z-ORDER is superseded by liquid clustering and is incompatible with it.
- **C**, **D** perpetuate a partitioning approach that's already failing.

→ [`../06-troubleshooting/04-liquid-clustering.md`](../06-troubleshooting/04-liquid-clustering.md)

---

### Q39 — C · *Domain 6*
`collect()` pulls results **to the driver**, which holds notebook state and the SparkContext. This is a **driver OOM**.

- **A** — ⭐ **more workers don't help a driver OOM**; the driver is a single node.
- **B**, **D** address executor-side problems.

→ [`../06-troubleshooting/06-cluster-diagnostics.md`](../06-troubleshooting/06-cluster-diagnostics.md)

---

### Q40 — C · *Domain 7*
For an **external** table, "Unity Catalog removes the table metadata but **does not delete the underlying data files**."

- **A**, **B** describe **managed** table behavior (deleted after a default 7-day recovery period, configurable 7–30 days).
- **D** is invented.

⭐ The single most testable managed-vs-external fact.

→ [`../07-governance/01-managed-vs-external.md`](../07-governance/01-managed-vs-external.md)

---

### Q41 — B · *Domain 7*
**`USE CATALOG` and `USE SCHEMA` are prerequisites** for interacting with anything inside a catalog or schema. The full chain is three grants at three levels.

- **A** — `MODIFY` is for writes.
- **C** — possible in theory, but the missing `USE` chain is the overwhelmingly common cause.
- **D** — `SELECT` is granted on the object, not the metastore.

→ [`../07-governance/03-security-hierarchy.md`](../07-governance/03-security-hierarchy.md)

---

### Q42 — A · *Domain 7*
**`ALL PRIVILEGES` deliberately excludes `MANAGE`** (along with `EXTERNAL USE SCHEMA` and `EXTERNAL USE LOCATION`) "to prevent unintended escalation." `MANAGE` — which controls privileges, transfers ownership, and deletes objects — must be granted explicitly.

→ [`../07-governance/04-privileges.md`](../07-governance/04-privileges.md)

---

### Q43 — B · *Domain 7*
A **column mask** is a SQL UDF that "takes the column value as input and returns the original value or a masked version" — exactly the full-vs-last-four requirement, typically using `is_account_group_member('hr')`.

- **A** — row filters control **which rows** are visible, not which **values**.
- **C** — `CHECK` constraints validate writes, not read visibility.
- **D** — blunt: it removes access to the whole table.

→ [`../07-governance/06-row-column-security.md`](../07-governance/06-row-column-security.md)

---

### Q44 — C · *Domain 7*
**`is_account_group_member()`** checks **account-level groups** — the modern standard. **`is_member()`** checks **workspace-local groups** and exists only for **legacy compatibility**.

- **A**, **B** return the identity, not group membership.
- **D** is invented.

→ [`../07-governance/06-row-column-security.md`](../07-governance/06-row-column-security.md)

---

### Q45 — B · *Domain 7*
**ABAC policies** attach at **catalog or schema level**, apply **automatically based on governed tags**, are **managed centrally by admins rather than table owners**, and offer **better performance than table-level UDFs**. Crucially, **new tables carrying the tag are protected automatically**.

- **A** — doesn't scale to hundreds of tables and won't cover new ones.
- **C** — same scaling problem, plus users may retain base table access.
- **D** — heavy-handed and still per-object.

⭐ Databricks explicitly **recommends ABAC** over table-level row filters and column masks.

→ [`../07-governance/07-abac-policies.md`](../07-governance/07-abac-policies.md)

---

## Next steps

1. Log every miss in [`WRONG-ANSWER-LOG.md`](WRONG-ANSWER-LOG.md) **with its domain**.
2. Reread the linked topic file for each miss.
3. Retake the relevant `SELF-CHECK.md`.
4. Wait a day or two, then take [`exam-2.md`](exam-2.md).

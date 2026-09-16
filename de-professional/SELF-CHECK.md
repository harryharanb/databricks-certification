# Professional — Self-Check

**Delta topics only.** Answer without looking.

⚠️ **This does not test Associate material**, which the Professional exam assumes cold. If any Associate `SELF-CHECK.md` still catches you out, fix that first.

---

## §1 — Python and testing

1. Why does putting logic in an importable package matter, beyond tidiness?
2. Which task type should production use, and how is the artifact built?
3. ⭐ What are the three library source types, and which is slowest to install?
4. Cluster-scoped library installed but the import still fails. Why?
5. ⭐ Order the four function types by preference, fastest first.
6. What's the signature of a Pandas UDF, and why is it faster?
7. ⭐ What does Photon do when it meets a UDF?
8. Two serverless UDF limits?
9. ⭐ Name the four `AUTO CDC` clauses and what each does.
10. Which AUTO CDC API is Python-only?
11. ⭐ What two columns does SCD Type 2 add, and how do you identify the current row?
12. ⭐ Why does `SEQUENCE BY` exist?
13. ⭐⭐ What can downstream consumers **not** do with an AUTO CDC target, and what do they do instead?
14. ⭐ When would you choose Structured Streaming over a pipeline?
15. ⭐⭐ Batches are exceeding a 10s SLA at peak. Two options both say "decrease the trigger interval to 5 seconds." What distinguishes the right one?
16. ⭐ Can the trigger interval be changed without touching the checkpoint?
17. ⭐ What do `assertDataFrameEqual` and `assertSchemaEqual` each compare?
18. ⭐ Why does `checkRowOrder` default to `False`?
19. ⭐⭐ What's the hidden danger of `assertDataFrameEqual` on a large DataFrame?
20. ⭐ Why does the testing objective mention `DataFrame.transform`?
21. ⭐ When should you set `max_retries: 0`?

## §2 — Ingestion

22. ⭐⭐ What's the **technical** reason bronze must be append-only?
23. ⭐ How do you build a pipeline handling both batch and streaming?
24. Three ways to handle a delete that must propagate downstream?
25. ⭐ Where do CDC events land, and where are they applied?

## §3 — Transformation

26. ⭐ `row_number` vs `rank` vs `dense_rank` on ties?
27. ⭐⭐ You add an `orderBy` to a `sum()` window. What silently changes?
28. ⭐ `rowsBetween` vs `rangeBetween`? Which is the default?
29. ⚠️ What does a window with no `partitionBy` do?
30. ⭐ What does `QUALIFY` do?
31. ⭐⭐ How does quarantining differ from `expect_or_drop`?
32. Two categories of bad data, and what detects each?
33. ⚠️ What do two output streams require?

## §4 — Sharing and Federation

34. ⭐ In one line: Delta Sharing vs. Lakehouse Federation?
35. Name the three Delta Sharing objects. Are shares writable?
36. ⭐⭐ Four things D2D can do that D2O can't?
37. ⭐ Two D2O authentication methods — which is preferable?
38. When is there no egress cost?
39. ⭐⭐ The two federation approaches — which uses only Databricks compute, and why does that matter?
40. ⭐ Which federation type is the Hive/Glue migration path?
41. ⚠️ Can you write through a foreign catalog?

## §5 — Monitoring and Alerting

42. ⭐ Four system table schemas and what each covers?
43. What's the retention exception to watch?
44. ⭐ Which system table gives historical job baselines across every job?
45. ⭐ Where does the pipeline event log live, and how do you query it?
46. ⭐ Three key `event_type` values?
47. ⭐⭐ Which event log field explains why an MV chose full over incremental refresh?
48. ⚠️ What happens if you delete the event log?
49. ⭐⭐ What do SQL Alerts catch that job notifications don't?
50. ⭐ Why does referential integrity need an alert rather than a constraint?

## §6 — Cost and Performance

51. ⭐⭐ What do deletion vectors do instead of rewriting files?
52. Which three operations benefit?
53. ⭐ Without Photon, which runtime does `MERGE` with deletion vectors need?
54. ⭐ Which command physically applies deletion vectors?
55. ⭐⭐ How many statistics columns do external vs. managed tables get?
56. ⚠️ Do statistics changes apply retroactively?
57. ⭐⭐ Why do statistics alone not guarantee data skipping?
58. ⭐ Name the CDF metadata columns and the four `_change_type` values.
59. ⭐⭐ How many rows does one `UPDATE` produce in a change feed?
60. ⭐⭐ Why does the CDF objective sit under "limitations of streaming tables"?
61. ⚠️ What is CDF incompatible with?
62. ⭐⭐ Which is available on serverless — Spark UI or query profile?
63. ⚠️ What does a `CartesianProduct` operator indicate?

## §7 — Security and Compliance

64. ⭐⭐ Pseudonymization vs. anonymization — which is still personal data?
65. ⭐ Why is deterministic hashing both useful and risky? What does salting cost you?
66. ⭐ Which layer should masking be applied in, and why not bronze?
67. ⭐⭐ Why is `DELETE` insufficient for GDPR erasure? Give the full sequence.
68. ⭐ Default history retention, and time travel after `VACUUM`?
69. ⭐⭐ What is the control-table pattern, and which layer is deleted first?
70. ⭐⭐ How do materialized views and streaming tables differ on deletion propagation?
71. ⚠️ Where might raw PII hide in an ingestion pipeline?
72. ⭐⭐ What is printed by `print(dbutils.secrets.get(...))`?
73. ⚠️ Where does secret redaction **not** apply?
74. ⭐ Widgets vs. secrets — which for what?

## §8 — Governance

75. ⭐ What does `BROWSE` allow, and what's unusual about it?
76. ⭐⭐ What's the single most valuable thing to put in a table comment?
77. ⭐ Two jobs tags do?
78. ⚠️ What happens to tags on `CLONE`?
79. ⭐ Which system table answers "where did this column go?"

## §9 — Debugging and Deploying

80. ⭐⭐ When is a plain repair the wrong remedy?
81. ⭐ Why parameterize the processing date?
82. ⭐⭐ You're on serverless and a task is slow. Which tools do you have?

## §10 — Data Modeling

83. ⭐⭐ Map facts, dimensions and aggregates onto Databricks objects.
84. ⚠️ What's needed to join a fact to an SCD Type 2 dimension correctly?
85. ⭐⭐ Given `user_id`, `post_id`, `post_time`, `date` — which to partition on, and why not the others?
86. ⭐⭐ Two benefits of liquid clustering over partitioning; two over Z-ORDER?
87. ⭐ What does bare `CLONE` default to?
88. ⭐⭐ What do **neither** clone type copy — and which omission has a governance consequence?
89. ⚠️⭐⭐ What breaks a shallow clone, and why can it happen unattended?
90. ⭐⭐ Marketing wants to share an aggregate with sales under different field names, excluding some fields. Best solution?
91. ⭐⭐ What does `ALTER TABLE … RENAME TO` actually change?
92. ⭐⭐ Task A and B succeed, C fails. What's the state?

---

<details>
<summary><strong>Answers</strong></summary>

1. It makes **unit testing possible without a workspace** — tests import and call functions directly. Notebook cells can only be tested end-to-end.
2. **`python_wheel_task`**, built via the bundle's **`artifacts`** block.
3. **PyPI packages, local wheels, source archives.** ⚠️ **Source archives** are slowest — they build at install time and need build tooling.
4. Cluster-scoped libraries install **at startup** — **restart the cluster**.
5. **Built-in → SQL UDF → Pandas UDF → Python UDF.**
6. **`pd.Series → pd.Series`.** It processes a **batch at a time via Apache Arrow** instead of row by row.
7. ⭐ **Photon does not accelerate UDFs — it falls back to the Spark runtime**, dropping the whole stage.
8. **1 GB memory limit** and **no internet access**.
9. **`KEYS`** (unique record identity) · **`APPLY AS DELETE WHEN`** (deletion condition) · **`SEQUENCE BY`** (chronological ordering) · **`STORED AS SCD TYPE 1|2`** — in that order; `APPLY AS DELETE WHEN` must precede `SEQUENCE BY` or it's a parse error.
10. ⭐ **`AUTO CDC FROM SNAPSHOT`**.
11. **`__START_AT`** and **`__END_AT`**. Current row = ⭐ **`__END_AT IS NULL`**.
12. ⭐ **CDC feeds arrive out of order.** Without explicit sequencing, "latest" means "last arrived" — which is wrong and hard to detect.
13. ⭐⭐ They **cannot stream directly from it.** They read its **change data feed** instead.
14. When you need something the framework doesn't offer — an **unsupported sink**, **custom state handling**, or **`foreachBatch`** with arbitrary logic.
15. ⭐⭐ The **reasoning**. The correct one says smaller batches prevent backup and spill. The distractor claims idle executors start the next batch while earlier tasks finish — **wrong, because micro-batches are sequential**.
16. ⭐ **Yes.** Trigger interval is a query option, not checkpoint state.
17. `assertDataFrameEqual` — **data and schema**. `assertSchemaEqual` — **schema only**: column names, data types, **nullability**.
18. ⭐ **DataFrame ordering is non-deterministic unless explicitly sorted.**
19. ⭐⭐ It **calls `.collect()` on both DataFrames** — pulling everything to the driver. **Driver OOM.** Use small fixtures.
20. ⭐ Because it makes transformations **named, isolated functions** that can be unit-tested individually — a testability pattern, not a style choice.
21. ⭐ For **non-idempotent** tasks — appends without dedup, emails/webhooks, external API calls. Serverless auto-retries by default.
22. ⭐⭐ **Spark structured streaming reads require an append-only source.** Update or delete rows and downstream streams fail unless `skipChangeCommits` is set (which ignores the change).
23. ⭐ **Change the trigger** — `AvailableNow` for batch, `ProcessingTime` for streaming. Same read, write and checkpoint.
24. **`skipChangeCommits`** (stream survives but ignores the delete) · **full refresh** downstream · **soft-delete flag with batched hard deletes**.
25. ⭐ **Land events append-only in bronze; apply them with `AUTO CDC` downstream.** Bronze stays replayable and streamable.
26. **`row_number`** always unique (1,2,3,4) · **`rank`** ties share then **skips** (1,2,2,4) · **`dense_rank`** ties share, **no skip** (1,2,2,3).
27. ⭐⭐ The default frame. **With `orderBy` it becomes a running total; without, it's the whole partition.** No error — different numbers.
28. **`rowsBetween`** counts **physical rows**; **`rangeBetween`** counts **ordering-column values** (ties count as one unit). ⭐ **`RANGE` is the default.**
29. ⚠️ **Moves everything to a single partition** — a global sort onto one executor. Almost always a bug at scale.
30. ⭐ Filters on a **window function result** without needing a subquery.
31. ⭐⭐ `expect_or_drop` gives you a **count**; quarantining gives you **the records themselves**, their source file, and which rule they failed — so the source can actually be fixed.
32. **Schema mismatch** → detected by **`_rescued_data`** (automatic). **Business rule violations** → detected by **your filter**.
33. ⚠️ **Two checkpoints.** Sharing one silently loses records.
34. ⭐ **Delta Sharing is outbound (give your data out); Lakehouse Federation is inbound (read someone else's in place).**
35. **Provider · Recipient · Share.** ⭐ **No — shares are read-only.**
36. ⭐⭐ **Notebooks · volumes · models · dynamic views** (row/column restrictions). Plus **no token management**.
37. **Bearer token** (long-lived) or **OIDC federation** (short-lived, exchanged). ⭐ **OIDC** is preferable.
38. ⭐ **Sharing within the same region.** Cross-region/cross-cloud may incur cloud vendor egress unless using SecureConnect.
39. ⭐⭐ **Catalog federation** uses only Databricks compute (reads object storage directly) — explicitly **cheaper and faster**. Query federation uses JDBC and the remote system's compute.
40. ⭐ **Catalog federation** — legacy Hive metastore, external Hive metastore, and AWS Glue are all sources.
41. ⚠️ **No — both federation types are read-only.** Neither migrates data either.
42. ⭐ **`billing`** (cost) · **`access`** (audit/lineage) · **`compute`** (utilization) · **`lakeflow`** (workloads).
43. ⚠️ **`compute.node_timeline` retains only 90 days** while most retain 365 — and it's the finest-grained utilization data.
44. ⭐ **`system.lakeflow.job_run_timeline`.**
45. A **hidden Delta table** `event_log_{pipeline_id}` in the pipeline's default catalog/schema. Query with **`event_log(<pipeline_id>)`**, or publish it to a visible location.
46. **`flow_progress`** (metrics + data quality) · **`update_progress`** (run state) · **`flow_definition`** (lineage).
47. ⭐⭐ **`planning_information`** — it records the `maintenance_type` chosen and why.
48. ⚠️ **The pipeline may fail to update on future runs.** It's operational state, not just a log.
49. ⭐⭐ **A pipeline that succeeded but produced wrong data** — staleness, volume anomalies, referential breaks. Job notifications only catch failures.
50. ⭐ Because **`FOREIGN KEY` constraints on Databricks are informational only and not enforced** — nothing prevents orphans, so you detect them after the fact.
51. ⭐⭐ **Mark rows as deleted in metadata**; reads apply the deletion vectors **at query time**. No file rewrite.
52. **`DELETE`, `UPDATE`, `MERGE`.**
53. ⭐ **DBR 14.3 LTS.** (With Photon, everything works from 12.2 LTS.)
54. ⭐ **`REORG TABLE … APPLY (PURGE)`.**
55. ⭐⭐ **External: first 32 columns. Managed: no limit** — predictive optimization selects them.
56. ⚠️ **No** — future writes only. Existing files need **`ANALYZE TABLE`**.
57. ⭐⭐ **Because without collocation every file spans the whole value range**, so min/max exclude nothing. Layout and statistics are both required.
58. **`_change_type`**, **`_commit_version`**, **`_commit_timestamp`**. Types: **`insert`, `update_preimage`, `update_postimage`, `delete`**.
59. ⭐⭐ **Two** — `update_preimage` and `update_postimage`. Unfiltered counts double-count updates.
60. ⭐⭐ Because **you cannot stream from an `AUTO CDC` target** — downstream must read its change feed. CDF is what makes SCD dimensions composable into a streaming pipeline.
61. ⚠️ **Row filters and column masks.** Also can't read CDF from a materialized view, or across non-additive schema changes.
62. ⭐⭐ **The query profile.** There is **no Spark UI on serverless**.
63. ⚠️ **A missing or non-equi join condition** — omitting join criteria turns any join into a cross join.
64. ⭐⭐ **Pseudonymization is reversible and is still legally personal data.** Anonymization is not reversible.
65. ⭐ Deterministic output means **joins still work** — and also means an unsalted hash is **reversible by dictionary attack**. Salting defeats that but ⚠️ **breaks cross-table joins** unless the salt is shared.
66. ⭐ **Silver.** Not bronze, because anonymizing bronze **destroys reprocessability** — it's the single source of truth. Protect bronze with access control instead.
67. ⭐⭐ Three reasons: the row is **still in the Parquet file** (deletion vector), Delta **retains 30 days of history**, and old files **remain in cloud storage**. Full sequence: **`DELETE` → `REORG TABLE APPLY (PURGE)` → `VACUUM`**.
68. **30 days** history by default; **7 days** time travel after `VACUUM`.
69. ⭐⭐ A **`gdpr_control_table`** with one row per "right to be forgotten" request, driving a scheduled `MERGE … WHEN MATCHED THEN DELETE`. ⭐ **Bronze is deleted first**, then propagated — otherwise reprocessing reinstates the record.
70. ⭐⭐ **Materialized views handle it automatically.** **Streaming tables require explicit handling** — manual delete plus `skipChangeCommits`, or a full refresh (with data-loss risk).
71. ⚠️ **`_rescued_data`** — malformed records land there as JSON **including their original values**.
72. ⭐⭐ **`REDACTED`.** The variable holds the real value and the connection works; display is redacted.
73. ⚠️⭐⭐ **To secrets written into a table or file.** Redaction covers notebook output only.
74. ⭐ **Widgets for configuration** (catalog, date, environment); **secrets for credentials**. Never a credential in a widget — widget values appear in the UI and run history.
75. ⭐ **Discover objects and read metadata** — unusually, **without `USE CATALOG`/`USE SCHEMA`** and without data access.
76. ⭐⭐ **The grain** — "one row per order line." It prevents the most common analytical error, double-counting from a join at the wrong level.
77. ⭐ **Discovery** (filter in Catalog Explorer) and ⭐ **enforcement** — governed tags are what **ABAC policies** key on.
78. ⚠️ **They are not copied.** Any ABAC protection keyed on them is silently lost.
79. ⭐ **`system.access.column_lineage`.**
80. ⭐⭐ When the **inputs** were wrong rather than the environment — a bad date, a wrong path, or a run needing a full refresh. A plain repair replays the same failing inputs.
81. ⭐ So it can be **overridden for backfills**. A job computing `current_date()` internally can only ever process today.
82. ⭐⭐ **Query profile and pipeline event log.** No Spark UI, no Spark logs on serverless.
83. ⭐⭐ **Facts → streaming tables** (append-only) · **Dimensions → `AUTO CDC`** (keyed upserts) · **Aggregates → materialized views** (must recompute, not append).
84. ⚠️ The **event time bounded between `__START_AT` and `__END_AT`** — joining on the key alone returns every version.
85. ⭐⭐ **`date`** — low cardinality, evenly distributed, matches the query filter. `post_id` is unique per row (one partition each), `user_id` is high-cardinality and skewed, `post_time` is a timestamp so partitions to the second.
86. ⭐⭐ **Over partitioning:** keys change without rewriting data; handles high cardinality and skew. **Over Z-ORDER:** it's **idempotent** (Z-ORDER isn't) and doesn't **lose effectiveness with multiple columns**.
87. ⭐ **DEEP** — the expensive one is the default.
88. ⭐⭐ Neither copies **Delta history, table description, commit metadata, or Unity Catalog tags**. ⭐ **The tags omission means ABAC protections don't follow the clone** — you get an unprotected copy.
89. ⚠️⭐⭐ **`VACUUM` on the source** — the clone references those files, so reads raise `FileNotFoundException`. It can happen unattended because **predictive optimization runs `VACUUM` automatically** on managed tables.
90. ⭐⭐ **A view** selecting only the approved fields with aliases. A `DEEP CLONE` duplicates data and goes stale immediately; clone captures a point in time, and this needs a live projection.
91. ⭐⭐ **Only the metastore reference.** No file movement, no transaction log entry, no new transaction log.
92. ⭐⭐ **A and B completed successfully; C may have partially completed.** There is **no cross-task transaction** — a failed task doesn't roll back its siblings.

</details>

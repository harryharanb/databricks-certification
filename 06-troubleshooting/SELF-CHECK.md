# Domain 6 — Self-Check

**10% of the exam.** Answer without looking. Miss more than three → reread `CHEATSHEET.md`.

---

## Jobs monitoring

1. ⭐ Which run view shows historical per-task trends for comparing against baselines?
2. Which view shows upstream blockers? Which shows slow tasks and overlap?
3. ⭐ How does Databricks determine whether a job run succeeded?
4. What does "Succeeded with failures" mean?
5. How long is run history retained, and what window does the runs list filter over?
6. What feature proactively warns you that a task is running longer than expected?

## Spark UI

7. ⚠️ Is the Spark UI available on serverless compute? What does that imply for a scenario?
8. What creates a stage boundary?
9. ⭐ How many partitions does one task process, and why does that matter for skew?
10. ⭐⭐ Name the five steps of the official Spark UI diagnostic workflow, in order.
11. ⭐ What do grayed-out boxes in the DAG mean — and are they a problem?
12. ⭐ Which percentiles does the stage task summary show?
13. What should you verify about executors to confirm adequate parallelism?
14. ⭐ When does the Streaming tab appear, and what's the batch processing health rule?
15. Which tool investigates hanging tasks? Which captures exceptions and OOM messages?

## Skew, shuffle, spill

16. ⭐⭐ What's the Spark UI signal for data skew?
17. ⭐⭐ A stage shows most tasks under 30 seconds, one over 10 minutes, min/median shuffle read ~400 MB and max over 5 GB. What's happening and what's the fix?
18. ⭐ Why doesn't adding more executors fix skew?
19. ⭐ Why would reducing `spark.sql.shuffle.partitions` make skew worse?
20. ⭐ Is salting wrong? Why isn't it the first answer?
21. ⭐ What two conditions must both hold for AQE to consider a partition skewed?
22. What causes a shuffle, and what's the single biggest win for reducing one?
23. ⭐ What is spill, and what two Spark UI columns reveal it?
24. ⭐⭐ To fix spill, do you increase or decrease shuffle partitions? Why?
25. What's the default `autoBroadcastJoinThreshold`, and how do you disable broadcasting?

## Liquid clustering

26. ⭐⭐ What does liquid clustering replace, and what's its core advantage over partitioning?
27. Does Databricks recommend it for new tables?
28. Name four situations where it's especially recommended.
29. ⭐ What's the syntax to enable it on a new table? On an existing unpartitioned table?
30. ⭐⭐ What does `CLUSTER BY AUTO` do, and what does it depend on?
31. ⭐ What's the maximum number of clustering keys?
32. Which data types can't be clustering keys?
33. ⭐ How many columns does Delta collect statistics on by default, and why does it matter here?
34. ⭐ You changed the clustering keys. Which command applies them to existing data?
35. Can a table use both liquid clustering and Z-ORDER?

## Predictive optimization

36. ⭐⭐ Which three operations does predictive optimization run automatically?
37. ⚠️ Which operation does it *not* perform as part of OPTIMIZE?
38. ⭐⭐ Which table types does it apply to — and which does it not?
39. When did it become the default, and for which accounts?
40. At which four levels can it be enabled or disabled?
41. What plan and runtime does it require?
42. ⭐ What compute runs it, and how is it billed?

## Cluster diagnostics

43. ⭐ A cluster fails with "insufficient instance capacity." Name three fixes.
44. ⭐ A cluster fails with "insufficient free addresses in subnet." What's the fix?
45. ⭐ Every cluster in the workspace fails to start. What should you suspect?
46. ⭐ Startup fails with an SSL error. What's the likely cause?
47. ⭐ What is `SPARK_STARTUP_FAILURE`, its typical timeout, and the recommended isolation technique?
48. Name three network requirements for classic compute startup.
49. ⭐ What's the most common cause of library conflicts, and name three fixes.
50. ⭐⭐ A notebook session crashes after a `collect()` call. What's the diagnosis and the fix?
51. ⭐⭐ Tasks are failing with OOM and the Spark UI shows heavy spill. Driver or executor problem? Fix?
52. ⭐ Where do you look to confirm an OOM or long GC pause?
53. What tool manages resource constraints from large interactive queries?
54. ⚠️ Can you set `spark.driver.memory` on serverless? How do you change memory instead?

---

<details>
<summary><strong>Answers</strong></summary>

1. ⭐ **Matrix view** — historical run data organized by task, color-coded green/red.
2. **Graph view** = task dependencies and upstream blockers. **Timeline view** = long-running tasks, dependencies and overlap.
3. ⭐ Based on the outcome of the job's **leaf tasks** — those with no downstream dependencies.
4. Some tasks failed, but the **leaf tasks succeeded**, so the run reports success overall.
5. **60 days** retention; the runs list filters within the last **48 hours**.
6. **Duration thresholds** (with notifications for slow jobs/tasks).
7. ⚠️ **No** — the Spark UI is not available on serverless. Any scenario requiring it implies **classic compute**.
8. A **shuffle**.
9. ⭐ **One task = one partition.** A stage finishes only when its slowest task finishes, so one oversized partition stalls the whole stage — that's what skew is.
10. ⭐⭐ **1. Jobs Timeline → 2. examine the longest stage → 3. check for skew or spill → 4. determine if it's I/O bound → 5. look for other causes.**
11. ⭐ **Skipped stages** — Spark avoided recomputing **cached or checkpointed** data. **Not a problem** — it means work was reused.
12. ⭐ **Min, 25th, median, 75th, max.**
13. That "tasks are executed on **multiple executors (nodes)**" — if everything lands on one executor, parallelism is the problem.
14. ⭐ Only when a **streaming job is active**. Rule: **process each batch within 80% of the batch interval**; beyond that, backlog accumulates.
15. **Thread dumps** for hanging/slow tasks; **driver logs** for exceptions and OOM.
16. ⭐⭐ **Max task duration (or max shuffle read) far exceeding the median.**
17. ⭐⭐ **Data skew.** Fix: **confirm AQE with skew join handling is active** so it automatically splits the oversized partition at runtime.
18. ⭐ The bottleneck is **a single task**, which still runs on **one core**. Extra executors just sit idle.
19. ⭐ Fewer partitions means each partition is **bigger** — worsening both skew and spill.
20. ⭐ **Salting isn't wrong** — it's a valid technique. It's just not the first move, because **AQE already does the equivalent automatically**. Reach for salting when AQE can't handle it.
21. ⭐ The partition must be **larger than `skewedPartitionThresholdInBytes` (256 MB)** **AND** more than **`skewedPartitionFactor` (5×)** the median. Both.
22. **Wide transformations** — `join`, `groupBy`, `orderBy`, `distinct`, `repartition`. Biggest win: ⭐ **a broadcast join**, which ships the small table to every executor so the large side never shuffles.
23. ⭐ A partition **didn't fit in executor memory** so it was **written to disk**. Columns: **Spill (Memory)** and **Spill (Disk)** — any non-zero value is a warning.
24. ⭐⭐ **Increase** them. More partitions = **smaller** partitions = each fits in memory.
25. **10 MB**; set it to **`-1`** to disable.
26. ⭐⭐ It **replaces partitioning and Z-ORDER**. Core advantage: **clustering keys can be redefined without rewriting existing data** (partition keys can't).
27. ⭐ **Yes** — recommended for **all new tables**.
28. Any four: **high-cardinality filter columns · significant data skew · rapidly growing tables · concurrent writes · varying/changing access patterns · partition keys too granular or too coarse**.
29. New: **`CREATE TABLE t (...) CLUSTER BY (col)`**. Existing unpartitioned: **`ALTER TABLE t CLUSTER BY (cols)`**.
30. ⭐⭐ It lets Databricks **select clustering keys automatically based on query patterns** and **adapt them as patterns shift**, adjusting only when the gain justifies the cost. It **depends on predictive optimization** and requires **DBR 15.4 LTS+**.
31. ⭐ **Four.**
32. ⭐ **Complex types — Struct, Map, Array.**
33. ⭐ The **first 32 columns**. Clustering keys **must have statistics collected**, so a key beyond column 32 won't work until stats collection is adjusted.
34. ⭐ **`OPTIMIZE table_name FULL;`** — a full recluster. Plain `OPTIMIZE` only clusters incrementally.
35. ⭐ **No** — liquid clustering is **incompatible with existing partitioning or Z-ORDER**.
36. ⭐⭐ **`OPTIMIZE`, `VACUUM`, and `ANALYZE`.**
37. ⚠️ ⭐ **`ZORDER`** — OPTIMIZE does not run ZORDER under predictive optimization.
38. ⭐⭐ Applies to **Unity Catalog managed tables** (Delta Lake **and** Iceberg). **Does NOT apply to external tables** or tables loaded as OpenSharing recipients.
39. **Enabled by default for accounts created on or after November 11, 2024**; existing accounts via gradual rollout through **August 2026**.
40. **Account** (admin only), **catalog**, **schema**, **table** — each needing owner or `MANAGE`. Settings **inherit from parents unless overridden**.
41. **Premium plan or above** (on supported regions), and **SQL warehouses or DBR 12.2 LTS or newer**.
42. ⭐ **Serverless compute for jobs**, billed via the **serverless jobs SKU**, **separate from typical workspace compute charges**.
43. ⭐ Any three: **try a different availability zone · switch instance types · use on-demand instead of spot · enable flexible node types**.
44. ⭐ **Use a different availability zone, expand the subnet CIDR range,** or clean up unused network resources.
45. ⭐ A **global init script failure** (`GLOBAL_INIT_SCRIPT_FAILURE`) — admin-configured scripts run on every cluster.
46. ⭐ **TLS inspection.** Fix: configure a **TLS inspection bypass for Databricks endpoints**.
47. ⭐ The **Spark driver failed to start within the timeout**, typically **"Timed out after 200 seconds."** Fix: **remove custom Spark configs and init scripts to isolate the issue**, and try a different instance type.
48. Any three: **outbound HTTPS to the control plane** · **DNS reachable on port 53** · **VPC endpoints / access to Databricks artifact storage** · **inbound traffic from the control plane allowed** (bidirectional routes).
49. ⭐ A clash with **libraries already pre-installed in the Databricks Runtime**. Fixes: **pin explicit versions · use notebook-scoped `%pip install` · check the DBR release notes · use an LTS runtime · restart the cluster after library changes**.
50. ⭐⭐ **Driver OOM** — `collect()` pulls results to the driver. Fix: ⭐ **increase driver memory by upgrading the driver node type. NOT more workers.**
51. ⭐⭐ **Executor OOM** — partitions too large. Fix: **increase shuffle partitions** (smaller partitions), **fix skew**, and/or use bigger worker nodes.
52. ⭐ **Driver logs** (and executor logs) — look for **OOM errors and long GC pauses**. Also check **Spark UI spill and skew** metrics.
53. **Query Watchdog.**
54. ⚠️ **No** — `spark.executor.memory` and `spark.driver.memory` are **not settable on serverless**. On Databricks generally you change memory by **selecting a different node type**.

</details>

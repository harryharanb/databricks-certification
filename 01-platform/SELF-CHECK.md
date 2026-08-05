# Domain 1 — Self-Check

Answer these without looking. If you miss more than two, reread `CHEATSHEET.md` before moving to Domain 2.

---

## Architecture

1. Where does the compute plane run for **serverless** vs. **classic**?
2. What lives in the control plane, and what lives in the compute plane?
3. What three things does the classic workspace storage bucket contain?
4. Which is an **account**-level concern and which is **workspace**-level: billing, metastore governance, running notebooks?
5. Name the three foundational technologies of the Databricks lakehouse.
6. Which medallion layer is the "single source of truth"?

## Delta Lake

7. What two physical things make up a Delta table?
8. What happens to files written by a transaction that **fails**?
9. What are the three stages of a Delta write under optimistic concurrency, and which stage do **append-only** writes skip?
10. What isolation level applies to **reads**? To **writes**?
11. Difference between `OPTIMIZE` and `VACUUM`?
12. Difference between schema **enforcement** and schema **evolution**?
13. Why are deadlocks impossible on Delta?

## Unity Catalog

14. Write the three-level namespace.
15. Which four object types are attached to the **metastore** rather than a catalog?
16. What's the difference between a **managed** and an **external** table?
17. Do privileges inherit upward or downward through the hierarchy?

## Compute

18. Which two access modes exist, and which one supports **R**?
19. What does "Auto" access mode pick, and what three things make it pick the other one?
20. What are the three mechanisms Lakeguard uses?
21. Order the four compute permission levels.
22. Which SQL warehouse types have **Predictive I/O**? Which has **Intelligent Workload Management**?
23. Startup time: serverless vs. pro SQL warehouse?
24. Name four things Photon does **not** accelerate.
25. From which DBR version is Photon on by default?
26. Your job needs an **init script**. Can it run on serverless? Why not?
27. Name five other things serverless can't do.
28. Which streaming triggers work on serverless, and which don't?
29. Are you charged **DBUs** for idle instances in a pool? Are you charged **anything**?
30. Which node is never a spot instance?
31. What can run on compute configured with **zero workers**?
32. Two things a **single-node** cluster cannot do?
33. Driver OOM during `collect()` — more workers, or a bigger driver?

## Cost

34. Which is cheaper per DBU: jobs compute or all-purpose?
35. How many bills do you pay for classic compute? For serverless?
36. Do tags reduce cost?
37. Which system table tracks usage, and what's the reporting delay?

---

<details>
<summary><strong>Answers</strong></summary>

1. **Serverless** → Databricks account, same region as the workspace. **Classic** → your AWS account, inside the workspace VPC.
2. Control plane: web app, notebooks UI, job scheduler, cluster manager, workspace metadata (Databricks-managed). Compute plane: **where data is processed**.
3. Workspace **system data**, the Unity Catalog **workspace catalog**, and **legacy DBFS**.
4. Billing → **account**. Metastore governance → **account**. Running notebooks/workloads → **workspace**.
5. **Apache Spark, Delta Lake, Unity Catalog.**
6. **Bronze.**
7. **Parquet data files + a file-based transaction log.**
8. They remain **untracked** — never visible, never corrupt table state; **VACUUM** removes them later.
9. **Read → Write → Validate and commit.** Append-only writes **skip the Read stage**.
10. Reads: **snapshot isolation.** Writes: **write-serializable isolation.**
11. `OPTIMIZE` **compacts small files** (performance). `VACUUM` **removes obsolete/untracked files** (storage cost).
12. Enforcement **validates data on write** and rejects mismatches. Evolution **updates the table structure without rewriting existing data**.
13. Databricks uses **optimistic concurrency, not locking** — with no locks there's nothing to deadlock on.
14. **`catalog.schema.object`**
15. **Storage credentials, external locations, connections, shares.**
16. **Managed:** UC controls governance **and** the underlying file storage. **External:** UC controls **governance only**.
17. **Downward** — a grant at catalog level is inherited by its schemas and tables.
18. **Standard** and **Dedicated**. **Dedicated** supports R.
19. Picks **Standard**, unless you select an **ML runtime**, a **GPU instance**, or **DBR below 14.3** → then **Dedicated**.
20. **Spark Connect** (decouples client from driver — no shared JVM/classpath), **container sandboxing** per user, **UDF sandboxing** (isolated egress, replicated client env).
21. **NO PERMISSIONS < CAN ATTACH TO < CAN RESTART < CAN MANAGE.**
22. Predictive I/O: **serverless and pro**. Intelligent Workload Management: **serverless only**.
23. Serverless **2–6 seconds**; pro **~4 minutes**.
24. **UDFs, RDD APIs, Dataset APIs, stateful streaming** — it falls back to the Spark runtime.
25. **DBR 9.1 LTS and above.**
26. **No** — init scripts are unsupported on serverless. Use **classic compute**.
27. Any five of: R, Scala in notebooks, RDD APIs, Spark UI, Spark logs, instance pools, compute policies, environment variables, most Spark configs, compute-scoped libraries, caching APIs, Maven coordinates, global temp views, Hive SerDe tables, JARs in notebooks, Container Services.
28. ✓ **`Trigger.AvailableNow()`** and `Trigger.Once()` (deprecated). ✗ **`Trigger.ProcessingTime(interval)`** and **`Trigger.Continuous(interval)`**.
29. **No DBUs** while idle. **Yes** — the **cloud provider still bills** for the underlying instances.
30. **The driver** — always on-demand.
31. **Only non-Spark commands.** Spark jobs require at least one worker.
32. It **cannot scale to zero workers** and **cannot be converted to a multi-node** setup.
33. **A bigger driver node type** — the driver holds notebook state and the SparkContext, and `collect()` pulls results to it.
34. **Jobs compute.**
35. Classic: **two** (Databricks DBUs + your cloud infrastructure). Serverless: **one** (infrastructure bundled).
36. **No** — tags **attribute** cost per group; they don't reduce it.
37. **`system.billing.usage`**, with **up to a 24-hour** delay.

</details>

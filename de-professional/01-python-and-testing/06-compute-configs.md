# 1.6 — Compute configs for environments and dependencies

> **Objective:** "Choose the appropriate configs for **environments and dependencies**, **high memory for notebook tasks**, and **auto-optimization to disallow retries**."

An oddly specific objective. Three distinct things, each a real production decision.

---

## 1. Environments and dependencies

🔗 Compute types, access modes and serverless limits are unchanged → [`../../de-associate/01-platform/`](../../de-associate/01-platform/). Dependency management → [`02-libraries-dependencies.md`](02-libraries-dependencies.md).

The Professional addition is choosing **per task**, not per job:

```yaml
tasks:
  - task_key: light_transform
    notebook_task: { notebook_path: ../src/transform.py }
    # serverless — no compute block at all

  - task_key: heavy_aggregation
    notebook_task: { notebook_path: ../src/aggregate.py }
    job_cluster_key: high_memory        # classic, memory-optimized

job_clusters:
  - job_cluster_key: high_memory
    new_cluster:
      spark_version: 15.4.x-scala2.12
      node_type_id: r5.4xlarge          # ⭐ memory-optimized family
      driver_node_type_id: r5.8xlarge   # ⭐ larger driver
      num_workers: 4
```

⭐ **Tasks in one job can use different compute.** Don't size the whole job for its heaviest step.

---

## 2. High memory for notebook tasks ⭐

⭐ **The driver is usually the constraint, not the workers.** It holds notebook state and the SparkContext, and receives everything `collect()`, `toPandas()` or a large `display()` pulls back.

| Symptom | Fix |
|---|---|
| ⭐ **Driver OOM after `collect()` / `toPandas()`** | ⭐ **Larger driver node** — *not* more workers |
| **Executor OOM, heavy spill** | More shuffle partitions; memory-optimized workers |
| Long GC pauses in driver logs | Bigger driver; collect less |
| ⭐ **`assertDataFrameEqual` on a large DataFrame** | ⚠️ It **calls `.collect()`** — use small fixtures |

⭐ **Memory-optimized instance families (r5, r6) are the lever**, alongside sizing the driver independently:

```yaml
node_type_id: r5.4xlarge
driver_node_type_id: r5.8xlarge     # ⭐ driver larger than workers
```

⚠️ **`spark.driver.memory` and `spark.executor.memory` cannot be set on serverless** — only six Spark properties are supported there. On Databricks generally you change memory by **choosing a node type**, not a config.

> [`../../de-associate/06-troubleshooting/06-cluster-diagnostics.md`](../../de-associate/06-troubleshooting/06-cluster-diagnostics.md)

---

## 3. ⭐ Disallowing retries

Serverless jobs **auto-optimize by automatically retrying failed tasks**. That's right for idempotent work and **dangerous otherwise**.

```yaml
tasks:
  - task_key: idempotent_load
    max_retries: 2                # safe — overwrite/merge semantics

  - task_key: send_notifications
    max_retries: 0                # ⭐ NOT idempotent — never retry
```

### When to disallow retries ⭐

| Task | Retries? |
|---|---|
| `MERGE` / `overwrite` into Delta | ✅ Idempotent — retry freely |
| Auto Loader ingest | ✅ Exactly-once by file path |
| ⭐ **`COPY INTO`** | ✅ Idempotent by default |
| ⚠️ **`append` without deduplication** | ❌ **Duplicates on retry** |
| ⚠️ **Sending emails / webhooks** | ❌ **Sends twice** |
| ⚠️ **Non-idempotent external API calls** | ❌ |
| ⚠️ **Anything writing outside Delta** | ❌ Unless proven idempotent |

> ⭐⭐ **A retry re-runs the task from the beginning.** If it partially completed, the retry duplicates that work. The same reasoning applies to repair runs — which is why Databricks recommends `overwrite`/`merge` over `append` for anything a job might re-run.

⭐ **The exception that proves the rule:** Auto Loader's default schema-evolution mode *deliberately* fails on a new column and expects a restart. There, retries are the mechanism — set `max_retries` to at least 1.

> [`../../de-associate/04-lakeflow-jobs/04-control-flow.md`](../../de-associate/04-lakeflow-jobs/04-control-flow.md) · [`../../de-associate/02-ingestion/03-schema-evolution.md`](../../de-associate/02-ingestion/03-schema-evolution.md)

---

## ⚠️ Sample question 5 `[OFFICIAL]`

> *Dashboards must be updated **every hour**. The pipeline takes **10 minutes** per run. Which configuration meets the SLA at **lowest cost**?*
>
> ⭐ **Answer: B — schedule a job to execute the pipeline once an hour on a NEW JOB CLUSTER.**

| Option | Why it loses |
|---|---|
| **A** — hourly on a **dedicated interactive cluster** | ⚠️ All-purpose compute has a **higher DBU rate**, and it idles 50 of every 60 minutes |
| ⭐ **B** — hourly on a **new job cluster** | ⭐ Jobs compute is **cheaper per DBU** and **terminates when the job ends** — you pay for 10 minutes |
| **C** — Structured Streaming, 60-minute trigger | ⚠️ Keeps a stream alive for an hourly batch |
| **D** — trigger on every new file arrival | ⚠️ Runs far more often than the hourly SLA requires |

⭐ **The reasoning generalises: for scheduled work, ephemeral jobs compute beats a long-lived cluster — cheaper rate and no idle time.** Requirements are a *ceiling*, not a target; running more often than the SLA needs is wasted spend.

---

## 🔑 Remember

- ⭐ **Tasks in one job can use different compute** — don't size for the heaviest step
- ⭐⭐ **Driver OOM → bigger driver, not more workers**; memory-optimized families (r5/r6); size the driver independently
- ⚠️ **`driver.memory`/`executor.memory` can't be set on serverless** — change node type instead
- ⭐ **Serverless auto-retries by default** — ⭐ **set `max_retries: 0` for non-idempotent tasks**
- ⭐ **A retry re-runs from the beginning** — prefer `overwrite`/`merge` over `append`
- ⭐ Auto Loader schema evolution is the **exception** — it *needs* a retry to resume
- ⭐⭐ **Scheduled work → jobs compute** (cheaper DBU, terminates on completion), not an interactive cluster (sample Q5)

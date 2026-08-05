# 🔁 Domain 6 — Pre-Exam Cheat Sheet

**10% · ~5 questions.** New section in May 2026. Read this in the last 5 minutes.

---

## Numbers to memorize ⭐

| Fact | Value |
|---|---|
| `skewJoin.skewedPartitionFactor` | **5** |
| `skewJoin.skewedPartitionThresholdInBytes` | **256 MB** |
| `spark.sql.shuffle.partitions` | **200** (`auto` on Databricks) |
| `autoBroadcastJoinThreshold` | **10 MB** (`-1` disables) |
| AQE `advisoryPartitionSizeInBytes` | **64 MB** |
| Max liquid clustering keys | **4** |
| Delta stats collected on | **first 32 columns** |
| Liquid clustering requires | **DBR 15.4 LTS+** (13.3 LTS to read/write) |
| `CLUSTER BY AUTO` requires | **DBR 15.4 LTS+** |
| Predictive optimization default from | **November 11, 2024** |
| Predictive optimization requires | **Premium plan+**, **DBR 12.2 LTS+** |
| Streaming health rule | Process each batch within **80%** of the batch interval |
| Completed Batches shown | **last 1,000** |
| Run history retention | **60 days** |
| Runs-list filter window | **48 hours** |
| `SPARK_STARTUP_FAILURE` timeout | **200 seconds** |
| Bootstrap timeout | **700 seconds** |

---

## Jobs monitoring ⭐

- ⭐⭐ **Matrix view = historical per-task trends (baselines)** · **Graph view = dependencies / upstream blockers** · **Timeline view = slow tasks & overlap**
- Run status graph = **last 48 hours**, failed/skipped/successful + **most frequent error types**
- ⭐⭐ **Job success judged on LEAF TASKS** → hence **"Succeeded with failures"**
- ⭐ **History 60 days; runs-list filter 48 hours**
- ⭐ **Duration thresholds** warn proactively
- Escalation: **matrix → graph → timeline → task detail → Spark UI**

---

## Spark UI ⭐

- ⚠️ **NOT available on serverless** → Spark UI scenarios imply **classic compute**
- **application → job → stage → task**; ⭐ **one task = one partition**; ⭐ **shuffles create stage boundaries**
- ⭐ A stage takes as long as its **slowest task**
- ⭐⭐ **Workflow: Jobs Timeline → longest stage → check skew/spill → I/O bound? → other causes**
- ⭐ **Grayed boxes = SKIPPED stages** (cached/checkpointed reuse — good)
- ⭐⭐ Stage metrics show **min / 25th / median / 75th / max**
- ⭐ Verify tasks run **across multiple executors**
- ⭐ **Streaming tab only for active streaming jobs**; **Processing Time** is the key graph
- ⭐ **Thread dumps** = hanging tasks · **driver logs** = exceptions/OOM
- **Query Profile** = SQL warehouse equivalent

---

## Skew / shuffle / spill ⭐⭐

| Bottleneck | Signal | Fix |
|---|---|---|
| ⭐ **Skew** | ⭐⭐ **Max duration / shuffle read ≫ median** | ⭐ **AQE skew join handling**; salting as fallback |
| ⭐ **Shuffle** | Large **Shuffle Read/Write** | ⭐ **Broadcast join**; filter earlier |
| ⭐ **Spill** | ⭐⭐ **Non-zero Spill (Memory)/(Disk)** | ⭐ **MORE shuffle partitions** |

### ⭐⭐ The official sample question

*Most tasks < 30 s, one task > 10 min. Min/median shuffle read ~400 MB, max > 5 GB.*
→ ⭐⭐ **"Confirm AQE with skew join handling is active to automatically split the oversized partition at runtime."**

Why the distractors fail:
- ⭐ **More executors don't fix skew** — one task still runs on one core
- ⭐ **Reducing shuffle partitions makes it WORSE** — bigger partitions
- ⭐ **Salting is right but not first** — AQE already does it automatically

Skew detection: partition must be **>256 MB** AND **>5× the median**.

⭐⭐ **For spill you want MORE shuffle partitions, not fewer.**
⭐ **Driver OOM → bigger driver, not more workers.**

---

## Liquid clustering ⭐

- ⭐⭐ **Replaces partitioning AND Z-ORDER** (incompatible with both)
- ⭐⭐ **Clustering keys can change WITHOUT rewriting data** — the core advantage
- ⭐ **Recommended for all new tables**
- Best for: **high-cardinality filters · skew · fast-growing tables · concurrent writes · changing access patterns · partition keys too granular/coarse**
- Syntax: **`CLUSTER BY (cols)`** · **`ALTER TABLE … CLUSTER BY`** · **`REPLACE PARTITIONED BY WITH CLUSTER BY`** (DBR 18.1+)
- ⭐⭐ **`CLUSTER BY AUTO`** (15.4 LTS+) — **predictive optimization picks and adapts the keys** from query patterns
- ⭐ **Max 4 keys**; types **Date, Timestamp, String, Integer, Float, Double, Decimal** — ⚠️ **no Struct/Map/Array**
- ⭐ Keys need **statistics** (Delta: **first 32 columns**)
- ⭐ **`OPTIMIZE`** = incremental · **`OPTIMIZE … FULL`** = full recluster (**use after changing keys**)

---

## Predictive optimization ⭐

- ⭐⭐ Automatically runs ⭐ **`OPTIMIZE` · `VACUUM` · `ANALYZE`**
  - **OPTIMIZE** = file sizes + incremental clustering
  - **VACUUM** = storage cost / unreferenced files
  - **ANALYZE** = statistics
- ⚠️ ⭐ **`OPTIMIZE` does NOT run `ZORDER`** here
- ⭐⭐ **Unity Catalog MANAGED tables only (Delta + Iceberg)** — ⭐ **NOT external tables**
- ⭐ Default for accounts created **on/after Nov 11, 2024**
- ⭐ Set at **account (admin) / catalog / schema / table**; **inherited unless overridden**
- ⭐ Needs **Premium+** and **SQL warehouse or DBR 12.2 LTS+**
- ⭐ Runs on **serverless**, billed via **serverless jobs SKU**, separate from workspace compute

---

## Cluster diagnostics ⭐

### Startup failures

| Symptom | Fix |
|---|---|
| ⭐ Insufficient **capacity** | ⭐ **Different AZ / instance type / on-demand not spot / raise quota** |
| ⭐ Insufficient **free IP addresses** | ⭐ **Different AZ or expand subnet CIDR** |
| ⭐ **Every** cluster fails | ⭐ **GLOBAL init script failure** |
| Can't reach control plane | **Outbound HTTPS, DNS port 53, VPC endpoints** |
| ⭐ **SSL errors** | ⭐ **TLS inspection — bypass for Databricks endpoints** |
| ⭐ **"Timed out after 200 seconds"** | ⭐ **`SPARK_STARTUP_FAILURE` → strip custom Spark configs + init scripts** |
| IAM/permission errors | **IAM trust relationships, instance profiles, secret scope** |

### Library conflicts

- ⭐ Usually clashes with **DBR pre-installed libraries**
- ⭐ Fixes: **pin versions · notebook-scoped `%pip` · check DBR release notes · restart after changes**

### OOM ⭐⭐

| | **Driver OOM** | **Executor OOM** |
|---|---|---|
| Cause | ⭐ **`collect()`, `toPandas()`, big `display()`** | ⭐ **Partitions too large; skew** |
| Fix | ⭐⭐ **BIGGER DRIVER — not more workers** | ⭐⭐ **More shuffle partitions; fix skew** |

- ⭐ Diagnose via **driver logs (OOM, long GC pauses)** and **Spark UI spill/skew**
- ⭐ **Query Watchdog** manages large interactive queries
- ⚠️ **`executor.memory`/`driver.memory` can't be set on serverless** — change **node type**

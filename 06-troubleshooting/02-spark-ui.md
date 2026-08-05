# 6.2 — Navigating the Spark UI

> **Objective:** Identify common performance bottlenecks … by **interpreting stage-level metrics in the Spark UI**.

---

## Accessing it

Navigate to your **cluster's page** in Databricks and click the ⭐ **"Spark UI"** button.

> ⚠️ **The Spark UI is NOT available on serverless compute** (Domain 1). Any scenario that requires reading the Spark UI implies **classic compute**.

---

## Prerequisites — the vocabulary ⭐

Before the UI makes sense, know the hierarchy:

```
APPLICATION
  └── JOB          (triggered by an action: count, write, display…)
        └── STAGE  (a set of tasks with no shuffle between them)
              └── TASK  (one unit of work on one partition)
```

| Concept | Role |
|---|---|
| **Driver** | Coordinates; holds notebook state and the SparkContext |
| **Worker / Executor** | Runs tasks on partitions |
| ⭐ **Stage boundary** | Created by a **shuffle** — this is why shuffles matter so much |
| ⭐ **Task** | **One task = one partition.** Task count = partition count |

> ⭐ **The key insight:** a stage's duration is bounded by its **slowest task**. If one task takes 10× the others, the whole stage waits. That's what skew *is*.

---

## The official diagnostic workflow ⭐⭐

The docs prescribe this **sequential** investigation:

| # | Step |
|---|---|
| 1 | ⭐ **Use the Jobs Timeline** to identify major pipeline or query issues |
| 2 | ⭐ **Examine the longest stage** — the one consuming the most time |
| 3 | ⭐⭐ **Check for skew or spill** |
| 4 | ⭐ **Determine whether the longest stage is I/O bound** |
| 5 | **Look for other causes** of slow stage runtime |

> ⭐⭐ **Memorize this order.** "Start at the timeline, go to the longest stage, then check skew and spill" is the answer to "how would you diagnose this?"

---

## Key tabs & pages ⭐

### Jobs tab / Job details page

- ⭐ **DAG visualization** showing operation sequencing and dependencies
- ⭐ **Grayed boxes represent SKIPPED stages** — where Spark avoided recomputing **cached or checkpointed** data

> ⭐ Grayed-out stages are **good news**, not a problem — they mean work was reused.

### Stages tab ⭐

Where objective 3 lives. Each stage exposes a **task metrics summary** with distribution across percentiles:

| Column | What to read |
|---|---|
| ⭐ **Duration** | ⭐ **Min / 25th / Median / 75th / Max** — the skew signal |
| ⭐ **Shuffle Read** / **Shuffle Write** | Data moved across the network |
| ⭐ **Spill (Memory)** / **Spill (Disk)** | ⭐ **Any non-zero value = memory pressure** |
| **GC Time** | High values → memory pressure |
| **Input / Output** | I/O volume |

> ⭐⭐ **The percentile distribution is the whole trick.** A healthy stage has min ≈ median ≈ max. **Max ≫ median means skew.**

### Task details page

- Task counts, executor assignments, **shuffle metrics**
- ⭐ Confirm "**tasks are executed on multiple executors (nodes)**" to maintain adequate **parallelism**

> ⭐ If all tasks land on one executor, you have a parallelism problem, not a data problem.

### Executors tab

Per-executor memory usage, GC time, shuffle, task counts, and **failed tasks**.

### Storage tab

Cached RDDs/DataFrames and how much of each is actually cached in memory.

### Streaming tab ⭐

**Appears only when a streaming job is active.**

| Metric | Meaning |
|---|---|
| **Input events** | Whether the application is receiving events. ⚠️ For **`TextFileStream` the count is always 0** — check **Completed Batches** instead |
| ⭐ **Processing Time** | ⭐ "One of the key graphs to understand the performance of your streaming job" |
| **Completed Batches** | Details for ⭐ **the last 1,000 batches** — event counts and duration per batch |

> ⭐⭐ **The streaming health rule:** "It is good if you can **process each batch within 80% of your batch processing time**." When processing time approaches or exceeds the batch interval, **backlog accumulates** and performance degrades.

---

## Other diagnostic tools ⭐

| Tool | Use |
|---|---|
| ⭐ **Thread dumps** | Investigating **hanging or slow tasks** |
| ⭐ **Driver logs** | **Capturing exceptions** — where you find OOM and GC messages |
| **Executor logs** | Task-specific investigation |

⚠️ **Log access varies by compute access mode.**

> ⭐ **Driver logs are where you confirm a driver OOM** — see `06-cluster-diagnostics.md`.

---

## The Query Profile (SQL warehouses)

For SQL warehouse workloads, the **Query Profile** is the equivalent tool — per-operator time, rows, and bytes. Use it where there's no Spark UI to open.

---

## 🔑 Remember

- ⭐ Access via the cluster page → **"Spark UI"** button; ⚠️ **not available on serverless**
- Hierarchy: **application → job → stage → task**; ⭐ **one task = one partition**; ⭐ **stages are separated by shuffles**
- ⭐ A stage takes as long as its **slowest task**
- ⭐⭐ Official workflow: **Jobs Timeline → longest stage → check skew/spill → is it I/O bound → other causes**
- ⭐ **Grayed boxes in the DAG = skipped stages** (cached/checkpointed data reused — a good sign)
- ⭐⭐ Stage task metrics show **min / 25th / median / 75th / max** — the **skew signal**
- ⭐ **Spill (Memory)** and **Spill (Disk)** columns — **non-zero means memory pressure**
- ⭐ Verify tasks run **across multiple executors** for parallelism
- ⭐ **Streaming tab appears only for active streaming jobs**; **Processing Time** is the key graph; **Completed Batches** shows the **last 1,000**
- ⭐⭐ **Streaming health: process each batch within 80% of the batch interval**
- ⭐ **Thread dumps** for hanging tasks · ⭐ **driver logs** for exceptions/OOM · executor logs for task detail
- **Query Profile** is the SQL warehouse equivalent

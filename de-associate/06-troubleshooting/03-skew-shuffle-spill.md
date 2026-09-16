# 6.3 — Skew, Shuffle & Spill ⭐⭐

> **Objective:** Identify common performance bottlenecks such as **data skew, shuffling, and disk spilling** by interpreting **stage-level metrics in the Spark UI**.

**This is the highest-value file in Domain 6.** The official sample question set opens with a data-skew question.

---

## The three bottlenecks at a glance ⭐⭐

| Bottleneck | What it is | Spark UI signal | Primary fix |
|---|---|---|---|
| ⭐ **Skew** | Data unevenly distributed across partitions — one task gets far more | ⭐⭐ **Max task duration / shuffle read ≫ median** | ⭐ **AQE skew join handling**; salting as fallback |
| ⭐ **Shuffle** | Data moved across the network between stages | ⭐ **Large Shuffle Read/Write**; many stages | ⭐ **Broadcast join**; fewer wide transformations |
| ⭐ **Spill** | Partitions too big for memory → written to disk | ⭐⭐ **Non-zero Spill (Memory) / Spill (Disk)** | ⭐ **More shuffle partitions**; more memory |

---

## Data skew ⭐⭐

### What it is

One or a few partitions contain **far more data** than the rest. Since a stage finishes only when its **slowest task** finishes, one oversized partition stalls everything — while the other executors sit idle.

### ⭐⭐ How to spot it in the Spark UI

Look at the stage's **task summary distribution**:

| Signal | Interpretation |
|---|---|
| ⭐⭐ **Max duration ≫ median duration** | **Skew** |
| ⭐⭐ **Max shuffle read ≫ min/median shuffle read** | **Skew** |
| Most tasks finish fast, one runs for minutes | **Skew** |

### ⭐ The official sample question

> *A data engineer notices a batch job's duration has doubled after a new data source was onboarded. In the Spark UI, the longest stage shows that most tasks finish in **under 30 seconds**, but **one task takes over 10 minutes**. The stage's task summary shows **Min/Median shuffle read near 400 MB while Max shuffle read exceeds 5 GB**.*
>
> **Which solution reduces the job runtime?**
>
> ⭐⭐ **Keyed answer: "Confirm adaptive query execution with skew join handling is active to automatically split the oversized partition at runtime."**

**Why the distractors fail — worth internalizing:**

| Distractor | Why it's wrong |
|---|---|
| "Increase cluster size to add more executors" | ⭐ **More executors don't help** — the bottleneck is **one task**, which still runs on one core. You'd just add idle capacity. |
| "Reduce `spark.sql.shuffle.partitions` to coalesce more work into fewer tasks" | ⭐ **Backwards** — fewer partitions makes each **bigger**, worsening skew and spill. |
| "Manually repartition using a salt key before the join" | ⭐ **Correct technique, wrong first move.** Salting works, but AQE **already does this automatically**. Check the built-in feature before hand-rolling. |

> ⭐⭐ **The lesson: for skew, check AQE first.** Manual salting is the fallback when AQE can't handle it.

### AQE skew join handling ⭐

AQE is **on by default** and **splits skewed tasks into evenly sized tasks**.

| Property | Default |
|---|---|
| `spark.databricks.optimizer.adaptive.enabled` | **`true`** |
| ⭐ `spark.sql.adaptive.skewJoin.enabled` | **`true`** |
| ⭐ `spark.sql.adaptive.skewJoin.skewedPartitionFactor` | **5** |
| ⭐ `spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes` | **256 MB** |

> ⭐ **A partition is considered skewed when it's both larger than `skewedPartitionThresholdInBytes` (256 MB) AND more than `skewedPartitionFactor` (5×) the median.** Both conditions.

### Manual remedies

| Technique | When |
|---|---|
| ⭐ **Salting** — add a random key component to spread hot keys | AQE can't handle it; extreme skew |
| **Filter/isolate hot keys** and process separately | A few known bad keys |
| ⭐ **Broadcast join** | The other side is small — avoids the shuffle entirely |

---

## Shuffling ⭐

### What it is

**Redistributing data across the network** so that rows with the same key land on the same executor. Triggered by **wide transformations**: `join`, `groupBy`, `orderBy`, `distinct`, `repartition`.

⭐ **A shuffle creates a stage boundary** — that's how you see them in the UI.

### Spotting it

- Large ⭐ **Shuffle Read / Shuffle Write** values in the stage metrics
- Many stages in the DAG
- Long stage durations dominated by network transfer

### Remedies ⭐

| Fix | Detail |
|---|---|
| ⭐⭐ **Broadcast join** | ⭐ Ships a **small table to every executor** so the **large side never shuffles** — the single biggest win when applicable |
| **Tune shuffle partitions** | ⭐ `spark.sql.shuffle.partitions` (default **200**, ⭐ **`auto` on Databricks**) |
| **AQE partition coalescing** | On by default — combines small partitions (`advisoryPartitionSizeInBytes` **64 MB**) |
| **Filter early** | Reduce data *before* the shuffle |
| **Avoid unnecessary wide transformations** | e.g. `dropDuplicates` on a subset instead of full `distinct` |

**Broadcast thresholds:**

| Property | Default |
|---|---|
| ⭐ `spark.sql.autoBroadcastJoinThreshold` | **10 MB** (⭐ **`-1` disables**) |
| `spark.databricks.adaptive.autoBroadcastJoinThreshold` | **30 MB** (AQE runtime) |

⚠️ **Broadcasting a large table OOMs executors** — that's when you *lower* the threshold.

---

## Spill ⭐⭐

### What it is

A partition **doesn't fit in executor memory**, so Spark **writes it to disk**. Disk is orders of magnitude slower than memory — spill is one of the most damaging and most fixable problems.

### ⭐⭐ How to spot it

| Column | Meaning |
|---|---|
| ⭐ **Spill (Memory)** | Size of the data in memory before spilling |
| ⭐ **Spill (Disk)** | Size actually written to disk |

> ⭐⭐ **Any non-zero spill is a warning sign.** These columns don't even appear when there's no spill.

### Remedies ⭐

| Fix | Why it works |
|---|---|
| ⭐⭐ **Increase `spark.sql.shuffle.partitions`** (or set `auto`) | **More partitions = smaller partitions = each fits in memory** |
| **Increase executor memory** (bigger node type) | More room per partition |
| ⭐ **Fix skew first** | A skewed partition is often *the* one spilling |
| **Filter/project earlier** | Less data to hold |
| ⚠️ **Avoid caching what you don't reuse** | Cache competes for the same memory |

> ⭐⭐ **The counter-intuitive point: for spill you want MORE shuffle partitions, not fewer.** This is exactly the trap in the sample question's distractor "reduce `spark.sql.shuffle.partitions` to coalesce more work into fewer tasks."

---

## Diagnostic decision table ⭐⭐

| Spark UI observation | Diagnosis | Fix |
|---|---|---|
| ⭐ **Max task duration ≫ median** | **Skew** | ⭐ **Verify AQE skew join handling**; then salt |
| ⭐ **Max shuffle read ≫ median shuffle read** | **Skew** | Same |
| ⭐ **Non-zero Spill (Disk)** | **Partitions too large** | ⭐ **Increase shuffle partitions**; more memory |
| **Huge Shuffle Read/Write** | **Excessive shuffling** | ⭐ **Broadcast join**; filter earlier |
| **Thousands of tiny tasks** | **Too many partitions** | Reduce shuffle partitions / rely on **AQE coalescing** |
| **High GC time** | **Memory pressure** | Bigger nodes; reduce caching |
| **All tasks on one executor** | **Poor parallelism** | Repartition; check partition count |
| ⭐ **Driver OOM after `collect()`** | **Driver memory** | ⭐ **Bigger driver node** (not more workers) |
| **Grayed-out stages** | ⭐ **Skipped — cached data reused** | ✅ Nothing to fix |

---

## 🔑 Remember

- ⭐⭐ **Skew signal: max task duration / shuffle read ≫ median.** A stage waits on its slowest task.
- ⭐⭐ **For skew, check AQE skew join handling FIRST** — it's on by default and splits oversized partitions at runtime. Salting is the fallback.
- ⭐ **Adding executors does NOT fix skew** — one task still runs on one core
- ⭐ Skew detection: partition must exceed **256 MB** *and* be **>5×** the median
- ⭐ **Shuffle = network redistribution**, caused by **wide transformations**, and **creates stage boundaries**
- ⭐⭐ **Broadcast join eliminates the shuffle of the large side** — threshold **10 MB**, **`-1` disables**
- ⭐⭐ **Spill = partition didn't fit in memory → written to disk.** Any **non-zero Spill (Memory)/(Disk)** is a warning.
- ⭐⭐ **Fix spill with MORE shuffle partitions** (smaller partitions), not fewer
- ⭐ `spark.sql.shuffle.partitions` default **200**, **`auto`** on Databricks
- ⭐ **Driver OOM → bigger driver**, not more workers
- ⭐ **Grayed-out stages are skipped (cached) — a good sign**

---

## Going deeper

> 📎 **How to actually implement salting** — for a skewed join vs. a skewed
> aggregation — and why a plain `repartition` on the key plus a random column
> looks like salting but doesn't survive a downstream join/groupBy →
> [`../../deep-dives/05-performance-tuning.md`](../../deep-dives/05-performance-tuning.md)
>
> Not required for the exam — the exam-relevant facts are all above.

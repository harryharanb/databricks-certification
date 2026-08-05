# 3.6 — Tuning Parameters ⭐

> **Objective:** Understand the basic tuning parameters (**`spark.sql.shuffle.partitions`**, **`spark.default.parallelism`**, **`spark.executor/driver.memory`**, **`spark.sql.autoBroadcastJoinThreshold`**) and **re-measure the performance**.

The objective names **four properties explicitly**. Know what each controls, its default, and when you'd change it.

---

## The four named parameters ⭐⭐

### 1. `spark.sql.shuffle.partitions`

| | |
|---|---|
| **Controls** | Number of partitions produced by a **shuffle** (joins, `groupBy`, `orderBy`, `repartition`) |
| **Default** | **200** (classic Spark) |
| **On Databricks** | ⭐ Can be set to **`auto`** — and **`auto` is the default on serverless** |
| **Too high** | Many tiny tasks → scheduling overhead dominates |
| **Too low** | Few huge tasks → **spill to disk**, poor parallelism, OOM risk |

> ⭐ **`auto`** "automatically determines this number based on the **query plan and the query input data size**." This is Databricks' auto-optimized shuffle — prefer it over hand-tuning.

```python
spark.conf.set("spark.sql.shuffle.partitions", "auto")
```

### 2. `spark.default.parallelism`

| | |
|---|---|
| **Controls** | Default partition count for **RDD** operations without an explicit value |
| **Default** | Typically **total cores across executors** |
| ⚠️ **Key distinction** | Applies to the **RDD API**. **DataFrame/SQL shuffles use `spark.sql.shuffle.partitions` instead.** |

> ⭐ **The testable contrast:** `spark.default.parallelism` → **RDD**; `spark.sql.shuffle.partitions` → **DataFrame/SQL**. Since Spark SQL and DataFrames are what you use on Databricks, **`spark.sql.shuffle.partitions` is the one that actually matters** — and RDDs aren't even supported on serverless or standard access mode.

### 3. `spark.executor.memory` / `spark.driver.memory`

| Property | Controls |
|---|---|
| **`spark.executor.memory`** | Heap memory **per executor** — where partitions are processed |
| **`spark.driver.memory`** | Heap memory for the **driver** — holds notebook state, the SparkContext, and results of `collect()` |

**Symptom → fix:**

| Symptom | Fix |
|---|---|
| **Driver OOM**, often after `collect()` / `toPandas()` / large `display()` | ⭐ **Increase driver memory** (or a bigger driver node) — *not* more workers |
| **Executor OOM**, or heavy **spill to disk** in the Spark UI | Increase executor memory, **increase shuffle partitions**, or fix skew |

> ⚠️ On Databricks you normally change these by **choosing a different node type**, not by hand-setting the property. And **most Spark configs — including these — are unsupported on serverless** (Domain 1).

### 4. `spark.sql.autoBroadcastJoinThreshold`

| | |
|---|---|
| **Controls** | Max table size Spark will **auto-broadcast** in a join |
| **Default** | **10 MB** |
| ⭐ **Disable with** | **`-1`** |
| **Databricks AQE equivalent** | `spark.databricks.adaptive.autoBroadcastJoinThreshold`, default **30 MB** |

**Raise it** when a dimension table is slightly too large to auto-broadcast but small enough to fit in executor memory.
**Set `-1`** when broadcasting is causing executor OOMs.

See `03-joins-unions.md` for broadcast join mechanics.

---

## Adaptive Query Execution (AQE) ⭐

> AQE is "**query re-optimization that occurs during query execution**." It uses **runtime statistics** gathered after shuffles and broadcasts to make better decisions than static compilation can.

### Four capabilities

1. **Dynamic join strategy switching** — converts **sort merge joins → broadcast hash joins** when runtime stats show a side is small enough
2. **Partition coalescing** — "combine small partitions into reasonably sized partitions" to improve I/O throughput and reduce overhead
3. ⭐ **Skew join handling** — **splits skewed tasks into evenly sized tasks** to prevent bottlenecks
4. **Empty relation detection** — replaces plan sections with empty relations where applicable

### Configuration properties ⭐

| Property | Default | Purpose |
|---|---|---|
| `spark.databricks.optimizer.adaptive.enabled` | **`true`** | Master on/off switch |
| `spark.sql.shuffle.partitions` | **200** (`auto` available) | Set to **`auto`** for auto-optimized shuffle |
| `spark.databricks.adaptive.autoBroadcastJoinThreshold` | **30 MB** | Runtime broadcast decision threshold |
| `spark.sql.adaptive.coalescePartitions.enabled` | **`true`** | Enable partition coalescing |
| `spark.sql.adaptive.advisoryPartitionSizeInBytes` | **64 MB** | Target coalesced partition size |
| `spark.sql.adaptive.coalescePartitions.minPartitionSize` | **1 MB** | Minimum coalesced partition size |
| ⭐ `spark.sql.adaptive.skewJoin.enabled` | **`true`** | Enable skew handling |
| ⭐ `spark.sql.adaptive.skewJoin.skewedPartitionFactor` | **5** | Skew detection multiplier |
| ⭐ `spark.sql.adaptive.skewJoin.skewedPartitionThresholdInBytes` | **256 MB** | Skew size threshold |

> ⭐⭐ **AQE is on by default and handles skew automatically.** This is the keyed answer to the official sample question about a skewed join: *"Confirm adaptive query execution with skew join handling is active to automatically split the oversized partition at runtime."* Manual salting is the fallback, not the first move.

---

## Setting Spark configuration

### Scopes

| Scope | Applies to |
|---|---|
| **Compute level** | All notebooks and jobs using that compute |
| **Notebook level** | The current SparkSession only |
| **Session level** | Serverless and SQL contexts |

### Syntax

```sql
SET spark.sql.ansi.enabled = true
```
```python
spark.conf.set("spark.sql.ansi.enabled", "true")
spark.conf.get("spark.sql.shuffle.partitions")     # read a value back
```

### ⭐ Serverless-supported properties (the complete list)

Only these work on serverless compute:

| Property | Default |
|---|---|
| `spark.databricks.execution.timeout` | **9000 seconds** (notebooks) |
| `spark.sql.legacy.timeParserPolicy` | `CORRECTED` |
| `spark.sql.session.timeZone` | `Etc/UTC` |
| ⭐ `spark.sql.shuffle.partitions` | **`auto`** |
| `spark.sql.ansi.enabled` | **`true`** |
| `spark.sql.files.maxPartitionBytes` | **128 MB** |

**Unsupported on serverless:** dynamic allocation, master/driver settings, JARs, runtime options. Databricks recommends platform-level alternatives like **autoscaling** instead.

> ⭐ Note what this means: **`spark.executor.memory` and `spark.driver.memory` cannot be set on serverless** — but `spark.sql.shuffle.partitions` can.

---

## "Re-measure the performance" ⭐

The objective explicitly requires **measuring after tuning**. The tools:

| Tool | Use |
|---|---|
| **Spark UI** | Stage-level metrics — task durations (min/median/max), shuffle read/write, **spill** |
| **Query Profile** (SQL warehouses) | Per-operator time, rows, bytes |
| **Lakeflow Jobs run history** | Compare current runtime against historical baselines |

**What to look for:**

| Signal | Meaning |
|---|---|
| ⭐ **Max task time ≫ median** | **Data skew** |
| **Spill to disk / memory** | Partitions too large → raise shuffle partitions or memory |
| **Huge shuffle read/write** | Consider a broadcast join |
| **Many tiny tasks** | Too many shuffle partitions |

> Deeper coverage of reading the Spark UI is Domain 6 → `../06-troubleshooting/`.

---

## Tuning decision table

| Symptom | Action |
|---|---|
| One task takes far longer than the rest | ⭐ **Verify AQE skew join handling is enabled**; salt as a fallback |
| Spill to disk in shuffle stages | **Increase `spark.sql.shuffle.partitions`** (or use `auto`) |
| Thousands of tiny tasks | **Decrease** shuffle partitions / rely on **coalescing** |
| Large table shuffled against a small one | **Broadcast** the small side; raise `autoBroadcastJoinThreshold` |
| Executor OOM during a broadcast | **Lower the threshold or set `-1`** |
| Driver OOM after `collect()` | ⭐ **Bigger driver** / more driver memory |
| Don't know where time goes | **Spark UI stage metrics / Query Profile** |

---

## 🔑 Remember

- ⭐ **`spark.sql.shuffle.partitions`: default 200**, controls **shuffle** output partitions (joins, groupBy, orderBy); **`auto` on Databricks/serverless**
- ⭐ **`spark.default.parallelism` → RDD API** · **`spark.sql.shuffle.partitions` → DataFrame/SQL**
- **`spark.driver.memory`** → driver, `collect()` results, notebook state · **`spark.executor.memory`** → per-executor processing
- **Driver OOM → bigger driver**, not more workers
- ⭐ **`spark.sql.autoBroadcastJoinThreshold`: default 10 MB; `-1` disables**
- AQE runtime broadcast threshold: **`spark.databricks.adaptive.autoBroadcastJoinThreshold`, 30 MB**
- ⭐ **AQE is ON by default** and does: **join strategy switching · partition coalescing · skew join handling · empty relation detection**
- ⭐ **`skewJoin.enabled=true`, `skewedPartitionFactor=5`, `skewedPartitionThresholdInBytes=256MB`**
- `advisoryPartitionSizeInBytes` = **64 MB**; `minPartitionSize` = **1 MB**
- Set configs via **`spark.conf.set()`** (Python) or **`SET`** (SQL); read with **`spark.conf.get()`**
- ⭐ **Serverless supports only 6 Spark properties** — `shuffle.partitions` yes, **`executor/driver.memory` no**
- **Re-measure** via the **Spark UI**, **Query Profile**, and **Jobs run history**
- ⭐ **Max task time ≫ median = skew**

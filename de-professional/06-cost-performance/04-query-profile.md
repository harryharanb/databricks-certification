# 6.4 — Query profile

> **Objective:** "Use the **query profile** to analyze the query and identify bottlenecks, such as **bad data skipping, inefficient types of joins, and data shuffling**."

🔗 Spark UI diagnosis — skew, spill, shuffle, the min/median/max signal — is unchanged → [`../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md).

⭐ **What's new is the query profile as a distinct tool**, and the three specific bottlenecks the objective names.

---

## Query profile vs. Spark UI ⭐

| | **Query profile** | **Spark UI** |
|---|---|---|
| Level | ⭐ **Logical/physical operators** | ⭐ **Stages and tasks** |
| Shows | Rows, bytes, **files pruned**, time per operator | Task durations, shuffle, spill |
| ⭐ **Serverless** | ⭐ **Available** | ⚠️ **Not available** |
| Answers | *Which operator is slow, and why?* | *Which task is slow, and why?* |

⭐⭐ **The serverless difference decides which tool you use.** With no Spark UI on serverless, the query profile is your only execution insight — which is exactly why the Professional exam names it as its own objective.

---

## The three bottlenecks the objective names ⭐

### 1. ⭐ Bad data skipping

**What to look for:** **files pruned vs. files read**. A selective filter that still reads every file means skipping isn't working.

| Cause | Fix |
|---|---|
| ⭐ Filter column **beyond the first 32** (external table) | `dataSkippingStatsColumns`, or use a managed table |
| Data **not collocated** | Liquid clustering on the filter column |
| Filter inside **JSON or a map** | Promote to a real column |
| Long string column | Poor statistics candidate |

> [`02-data-skipping.md`](02-data-skipping.md)

### 2. ⭐ Inefficient join types

**What to look for:** the join **operator name** in the plan.

| Operator | Meaning |
|---|---|
| ⭐ **BroadcastHashJoin** | Small side broadcast — ⭐ **usually what you want** |
| **SortMergeJoin** | Both sides shuffled and sorted — expensive |
| ⚠️ **CartesianProduct / BroadcastNestedLoopJoin** | ⚠️ **Missing or non-equi join condition** |

| Cause | Fix |
|---|---|
| Small table not broadcast | Raise `spark.sql.autoBroadcastJoinThreshold`, or `broadcast()` hint |
| Broadcast causing executor OOM | Lower the threshold, or `-1` |
| ⚠️ **Cartesian product** | ⚠️ **A missing `ON` clause turns any join into a cross join** |

⭐ **AQE can convert a sort-merge join to a broadcast hash join at runtime** once it sees real statistics — so the operator in the profile may differ from the one in the plan.

> [`../../de-associate/03-transformation/03-joins-unions.md`](../../de-associate/03-transformation/03-joins-unions.md)

### 3. ⭐ Data shuffling

**What to look for:** large **shuffle read/write** volumes, and many exchange operators.

| Cause | Fix |
|---|---|
| Large table shuffled against a small one | ⭐ **Broadcast join** |
| Too many/few shuffle partitions | `spark.sql.shuffle.partitions` (or `auto`) |
| ⚠️ **Window with no `partitionBy`** | ⚠️ **Everything to a single partition** |
| Unnecessary wide transformations | `dropDuplicates(subset)` over full `distinct` |

---

## Diagnostic order ⭐

```
1. Is the query reading far more data than it needs?
      → DATA SKIPPING problem. Fix layout/statistics FIRST.

2. Is one operator dominating the time?
      → look at its type:
           SortMergeJoin on a small table  → broadcast it
           CartesianProduct                → ⚠️ missing join condition
           Exchange with huge volume       → reduce the shuffle

3. Is work UNEVENLY distributed?
      → SKEW. Spark UI: max task time >> median.
        Verify AQE skew join handling is on.

4. Only now consider more compute.
```

⭐⭐ **Order matters.** Fixing skew on a query that reads 100× the data it needs is optimizing the wrong layer — and adding compute to bad data skipping just scans the excess faster.

---

## 🔑 Remember

- ⭐⭐ **Query profile = operator level; Spark UI = stage/task level**
- ⭐⭐ **The query profile works on serverless; the Spark UI does not** — often your only option
- ⭐ **Bad data skipping** → check **files pruned vs. read**; fix statistics and layout
- ⭐ **Inefficient joins** → check the operator: **BroadcastHashJoin** good, **SortMergeJoin** costly, ⚠️ **CartesianProduct means a missing join condition**
- ⭐ **AQE may switch join strategy at runtime** — the profile can differ from the plan
- ⭐ **Shuffling** → broadcast the small side; tune shuffle partitions; ⚠️ never window without `partitionBy`
- ⭐⭐ **Diagnose in order: skipping → operators → skew → compute.** More compute never fixes bad skipping

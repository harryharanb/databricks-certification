# 6.1 — Jobs Monitoring & Run History

> **Objective 1:** Identify **trends in job performance** using the **Lakeflow Jobs run history view** to compare current execution times against **historical baselines**.
>
> **Objective 2:** Use the Lakeflow Jobs UI to monitor pipeline health by interpreting **job statuses**, viewing **DAG-based task graphs to spot upstream blockers**, and tracking **pipeline run times and failure rates**.

> ⭐ **Full coverage is in Domain 4** → [`../04-lakeflow-jobs/08-monitoring-repair.md`](../04-lakeflow-jobs/08-monitoring-repair.md). This file is a focused recap through the troubleshooting lens.

---

## The three run views — matched to the objective ⭐⭐

The objective names three distinct monitoring tasks. Each maps to a different view:

| Objective wording | View | What it shows |
|---|---|---|
| ⭐ **"Compare current execution times against historical baselines"** | ⭐ **Matrix view** | **Historical run data organized by task**, color-coded (**green = success, red = failure**) |
| ⭐ **"Spot upstream blockers"** via DAG | ⭐ **Graph view** | **Task dependencies**; clickable nodes reveal runtime, cluster info, metrics |
| ⭐ **"Track pipeline run times"** / find slow tasks | ⭐ **Timeline view** | "Tasks taking a long time to complete, **dependencies and overlap**" |

> ⭐⭐ **Match the view to the question.** *"Is this task degrading over time?"* → **matrix**. *"What's blocking this?"* → **graph**. *"Where is time going within a run?"* → **timeline**.

---

## Tracking failure rates ⭐

The **run status graph** shows "the number of runs completed in the **last 48 hours**," broken into **failed, skipped, and successful** — and highlights "the **most frequent error types** from the selected time range."

**Runs list filters:** job name · pipeline type (ETL, Ingestion, MV/ST, Database Table Sync) · **run status** · **error codes** · ⭐ **time ranges within the last 48 hours**

The jobs list shows the creator, the trigger, and ⭐ **the result of the last five runs** — a quick at-a-glance trend.

---

## Job statuses ⭐

> Job success is determined by the outcome of the job's ⭐ **leaf tasks** — those with **no downstream dependencies**.

| Status | Meaning |
|---|---|
| **Succeeded** | All leaf tasks succeeded |
| ⭐ **Succeeded with failures** | ⭐ Some tasks failed, but **leaf tasks** succeeded |
| **Failed** · **Skipped** · **Timed Out** · **Canceled** | — |

Task-level statuses from `Run if` conditions: ⭐ **`Upstream failed`** and ⭐ **`Excluded`**.

> ⭐ **"Succeeded with failures" is the interpretation trap.** A job reporting overall success can still contain a failed intermediate task. If a scenario says "the job shows success but data is missing," this is the likely cause.

---

## Retention windows ⭐

| Window | Value |
|---|---|
| ⭐ **Run history retention** | **60 days** |
| ⭐ **Runs list filtering** | **48 hours** |
| Last-runs summary in the jobs list | **5 runs** |

> ⭐ **Two different windows.** History is kept **60 days**, but the runs-list filter only spans **48 hours**.

---

## Diagnosing a slow job ⭐

```
1. MATRIX VIEW    → Is this run slower than the historical baseline?
                    Is one task consistently red/slow?
        ↓
2. GRAPH VIEW     → Which upstream task is blocking?
                    Did a dependency fail or run long?
        ↓
3. TIMELINE VIEW  → Within this run, where is the time going?
                    Which tasks overlap, which serialize?
        ↓
4. TASK DETAIL    → Click the node: runtime, cluster, metrics
        ↓
5. SPARK UI       → Stage-level metrics → skew / spill / shuffle
                    (see 02-spark-ui.md and 03-skew-shuffle-spill.md)
```

> ⭐ **This escalation path is the shape of the domain**: job-level monitoring narrows the problem; the **Spark UI** diagnoses the cause.

---

## Notifications & thresholds

- Notifications at ⭐ **task level or job level**
- ⭐ **Duration thresholds** trigger warnings when a task exceeds expected completion time — the proactive form of "comparing against historical baselines"
- **Streaming backlog thresholds** alert on backlog metrics

---

## Related: repair vs. retry

| | **Retries** | **Repair** |
|---|---|---|
| Trigger | **Automatic** | **Manual**, after fixing the root cause |
| Scope | The failing task | **Unsuccessful tasks + their dependents** (successful tasks are **not** rerun) |

⚠️ **Repair reruns tasks from the beginning** → tasks must be **idempotent** (overwrite/merge, not append).

---

## 🔑 Remember

- ⭐⭐ **Matrix view = historical per-task trends** (baselines) · **Graph view = dependencies/upstream blockers** · **Timeline view = slow tasks and overlap**
- ⭐ Run status graph covers the **last 48 hours** — failed/skipped/successful plus **most frequent error types**
- Jobs list shows the **last five runs** per job
- ⭐⭐ **Job success is judged on LEAF TASKS** → hence **"Succeeded with failures"**
- Statuses: **Succeeded · Succeeded with failures · Failed · Skipped · Timed Out · Canceled** (+ `Upstream failed`, `Excluded`)
- ⭐ **Run history retained 60 days; runs-list filter spans 48 hours**
- ⭐ **Duration thresholds** proactively warn when a task exceeds its expected time
- Escalation path: ⭐ **matrix → graph → timeline → task detail → Spark UI**
- **Repair** reruns unsuccessful tasks + dependents; **retries** are automatic

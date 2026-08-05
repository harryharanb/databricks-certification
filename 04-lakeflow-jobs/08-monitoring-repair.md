# 4.8 — Monitoring & Repair

> **Objective:** Implement control flows (**retries** …) using Lakeflow Jobs.
>
> ⭐ This file also directly supports **Domain 6** objectives on the Lakeflow Jobs run history view and DAG-based monitoring — study it once, use it twice.

---

## The runs list

Click **Jobs & Pipelines** in the sidebar to see all jobs and pipelines, showing "the creator, the trigger (if any), and **the result of the last five runs**."

**Unified runs list** — "running and recently completed runs for all jobs and pipelines in a workspace." Filter by:

- Job name
- Pipeline type (ETL, Ingestion, MV/ST, Database Table Sync)
- **Run status**
- **Error codes**
- ⭐ **Time ranges within the last 48 hours**

**Run status graph** — shows "the number of runs completed in the **last 48 hours**," broken into **failed, skipped, and successful** runs, and highlights "the **most frequent error types** from the selected time range."

---

## The three run views ⭐

| View | Shows |
|---|---|
| ⭐ **Graph view** | **Task dependencies** (the DAG); clickable nodes reveal runtime, cluster info, and metrics — ⭐ **use this to spot upstream blockers** |
| ⭐ **Timeline view** | "Tasks that are **taking a long time** to complete, understand **dependencies and overlap**" — for optimization |
| ⭐ **Matrix view** | **Historical run data organized by task**, color-coded (**green = success, red = failure**) — ⭐ **use this to spot a task that fails repeatedly** |

> ⭐ **Match the view to the question:** *"which upstream task is blocking?"* → **graph**. *"which task is slow / where's the overlap?"* → **timeline**. *"is this failing consistently over time?"* → **matrix**.

---

## Run statuses ⭐

> Databricks "determines whether a job run was successful based on the outcome of the job's ⭐ **leaf tasks**" — tasks with **no downstream dependencies**.

**Run outcomes:**

| Status | Meaning |
|---|---|
| **Succeeded** | All leaf tasks succeeded |
| ⭐ **Succeeded with failures** | Some tasks failed but the **leaf tasks** succeeded |
| **Failed** | — |
| **Skipped** | — |
| **Timed Out** | Exceeded the configured timeout |
| **Canceled** | — |

Plus the task-level statuses from `Run if` conditions: ⭐ **`Upstream failed`** and ⭐ **`Excluded`**.

> ⭐⭐ **"Succeeded with failures" is the counter-intuitive one.** Because success is judged on **leaf tasks only**, a job can report overall success while an intermediate task failed — as long as nothing downstream of it needed it. Worth knowing as a distractor.

---

## Retention & export

- ⭐ **Run history is retained for 60 days** for both jobs and pipelines
- Export notebook results as **HTML**
- Download **job run logs** for archival

> ⚠️ Note the two different windows: the **runs list filters within 48 hours**, but **history is retained 60 days**.

---

## Repair runs ⭐

> A repair run allows "running **only the subset of unsuccessful tasks and any dependent tasks**" without re-executing completed work — conserving time and compute.

### What gets rerun

| | |
|---|---|
| ✅ **Rerun** | All **unsuccessful (failed or canceled)** tasks |
| ✅ **Rerun** | Any tasks **dependent on** those unsuccessful tasks |
| ❌ **Not rerun** | ⭐ **Successful tasks** |

### Retries vs. repair ⭐

| | **Retries** | **Repair** |
|---|---|---|
| Who initiates | ⭐ **Automatic** | ⭐ **Manual** |
| When | Immediately on failure | **After you fix the root cause** |
| Applies to | The failing task | Unsuccessful tasks **+ their dependents** |
| Continuous jobs | **Exponential backoff** when consecutive failures exceed a threshold | — |

### Limitations ⚠️

| Limitation | Detail |
|---|---|
| ⭐ **Idempotency required** | "A repair **re-runs each unsuccessful task from the beginning**" and **may duplicate output** if a task partially succeeded before failing |
| ⭐ **Multi-task jobs only** | Repair requires **two or more tasks**; single-task jobs use **Run now** |
| ⭐ **Cluster recreation** | When tasks share job clusters, "a repair run **creates a new job cluster**" |
| **Duration tracking** | Displayed duration spans from the **initial run start** through **final repair completion** |
| **Task state** | Repairs use **run state**, not disabled status (disabled tasks can be forced via the API) |

### Before repairing ⭐

> **Review task output logic and implement idempotent operations — `overwrite`/`merge` rather than `append`.**

This is the same guidance as for retries (`04-control-flow.md`): **append + rerun = duplicates.**

---

## Notifications

- ⭐ Set at the **task level or the job level**
- **Duration thresholds** trigger warnings when tasks exceed expected completion time
- **Streaming backlog thresholds** alert on backlog metrics
- Notifications for **slow-running** jobs and tasks

---

## 🔑 Remember

- Runs list filters by name, type, **status, error code, and time within the last 48 hours**
- Run status graph covers the **last 48 hours** — failed / skipped / successful, plus **most frequent error types**
- ⭐ **Graph view = dependencies & upstream blockers** · **Timeline view = slow tasks & overlap** · **Matrix view = historical per-task status (green/red)**
- ⭐⭐ **Job success is determined by LEAF TASKS** (no downstream dependencies)
- ⭐ Statuses: **Succeeded · Succeeded with failures · Failed · Skipped · Timed Out · Canceled** (+ `Upstream failed`, `Excluded`)
- ⭐ **Run history retained 60 days**; runs-list filtering covers **48 hours**
- ⭐ **Repair reruns only unsuccessful tasks + their dependents — successful tasks are NOT rerun**
- ⭐ **Retries = automatic; repair = manual after fixing the cause**
- ⚠️ **Repair requires 2+ tasks**; single-task jobs use **Run now**
- ⚠️ **Repair creates a NEW job cluster** when tasks share job clusters
- ⭐ **Repair reruns tasks from the beginning → make them idempotent (overwrite/merge, not append)**
- Notifications at **task or job level**, with **duration thresholds**

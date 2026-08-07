# 🔁 Domain 4 — Pre-Exam Cheat Sheet

**16% · ~7 questions.** Lakeflow Jobs (formerly Workflows). Read this in the last 5 minutes.

---

## Numbers to memorize ⭐

| Fact | Value |
|---|---|
| Default max concurrent runs | **1** (excess runs **SKIPPED**) |
| Job run queueing | **enabled by default (UI jobs)**, up to **48 hours** |
| `For each` default concurrency | **1 (sequential)** |
| `For each` direct JSON limit | **5,000 characters** |
| `For each` task values limit | **48 KB** ⭐ largest |
| `For each` job parameters limit | **10,000 characters** |
| File arrival check frequency | **~every minute** (best effort) |
| File arrival, no file events | **50 jobs/workspace**, **10,000 files** |
| Table update max tables per trigger | **10** |
| Table update jobs per trigger | **1,000** |
| Max dependent views per monitored view | **10** |
| SQL task output limit | **1,000 rows / 48 KB**, kept **7 days** |
| Run history retention | **60 days** |
| Runs-list filter window | **48 hours** |
| Serverless standard perf startup | **4–6 minutes** |

---

## Concepts

- ⭐ **Job** (orchestration unit) · **Task** (unit of work) · **Trigger** (what starts it)
- Tasks form a ⭐ **DAG**; upstream before downstream, **as many in parallel as possible**
- Compute: ⭐ **jobs compute (cheap, ephemeral)** · **serverless** · all-purpose (wrong for production)
- Serverless jobs: ⭐ **require UC + standard access mode**, **no cluster-creation permission needed**, auto **autoscaling + Photon**
- Serverless task types: **notebook, Python script, dbt, Python wheel, JAR (preview)**
- ⭐ **Serverless auto-retries — disable for non-idempotent jobs**

## Task types

- ⭐ The four named: **notebook · SQL · dashboard · pipeline**
- **18+** total; ⭐ **control flow tasks: Run Job · If/else · For each**
- **Run Job** calls another job (modular orchestration)
- ⭐ **Notebook params → `dbutils.widgets`**; Python script → command-line args
- **Timeout exceeded → status `Timed Out`**
- Notifications: **task level OR job level**

## Run if conditions ⭐⭐

| `Run if` | Unmet status |
|---|---|
| ⭐ **All succeeded** (default) | `Upstream failed` |
| **At least one succeeded** | `Upstream failed` |
| **None failed** (+ at least one ran) | `Upstream failed` |
| ⭐ **All done** | *(never unmet)* |
| **At least one failed** | `Excluded` |
| **All failed** | `Excluded` |

- ⭐⭐ **Success-path conditions unmet → `Upstream failed`. Failure-path conditions unmet → `Excluded`.**
- ⭐ **Excluded CASCADES** down the chain
- ⭐ **`All done`** = always-run cleanup/notification pattern
- ⭐ **`Run if` reacts to STATUS · `If/else` evaluates a BOOLEAN EXPRESSION**

## Control flow

- ⭐ **If/else condition task = branching**; **For each task = looping**
- ⚠️ **Cannot nest `For each` in `For each`**
- ⭐ **`For each` default concurrency = 1 (sequential)** — parallelism must be set
- Reference iteration: ⭐ **`{{input}}`** / **`{{input.<key>}}`**
- ⚠️ **Downstream tasks depend on the parent `For each`, never the nested task**
- **Retry interval measured from the START of the failed run** to the retry
- **Continuous jobs → exponential backoff**
- ⭐ Make tasks **idempotent — overwrite/merge, not append**

## Triggers ⭐⭐

**Six: scheduled (cron) · table update · file arrival · model update (Beta) · continuous · manual**

**File arrival:**
- ⭐ Requires **UC** + **volume or external location**; **`READ`** on location + **`CAN MANAGE`** on job
- ⭐ Checks **~every minute**, **recursive** through subdirectories
- ⭐ **Only NEW files trigger — overwrites do NOT**
- ⭐ **No wildcards, no external tables** in the path
- ⭐ **Cooldown = at most one run per interval** · **Debouncing = wait after last file, timer resets**

**Table update:**
- ⭐ **Max 10 tables per trigger**; needs ⭐ **`SELECT`** privileges
- Supports: **UC Delta & Iceberg managed, UC external backed by Delta, MVs, streaming tables, UC views/metric views**
- ⭐ Multiple tables: fire on **ANY** or **ALL**
- ⭐ **Minimum time between triggers** (cooldown) · **wait after last change** (batches, resets)
- Runs "**without knowledge of the processes that update a table**"

⭐ **Both data-driven triggers are essentially free** (cloud listing costs only).

## Choosing a trigger ⭐⭐

> **Time-based fires on the clock regardless of data. Data-driven fires because data arrived.**

| Scenario | Answer |
|---|---|
| Files arrive unpredictably | **File arrival** |
| Run when upstream tables refresh | **Table update** |
| Must wait for **all** sources | ⭐ **Table update, ALL tables** |
| Updates arrive in **batches** | ⭐ **Wait after last change** / **debouncing** |
| Avoid running with no new data | **Data-driven** |
| No continuously running poll cluster | **Table update** |
| Fixed business cadence (6am report) | **Scheduled** |
| Limit run frequency | **Cooldown / min time between triggers** |
| Task B after task A **in the same job** | ⚠️ **Task dependency, not a trigger** |
| Reuse a whole workflow | **`Run Job` task** |

⚠️ **Disqualifiers:** no UC → scheduled · overwritten files → won't fire · >10 tables → over the limit · wildcards → unsupported

## Parameters

- ⭐ **`{{ }}`** syntax; **NOT evaluated as expressions**
- ⭐ **`{{job.trigger.type}}`** → periodic / one_time / file_arrival / table / model
- ⭐ **`{{tasks.<name>.values.<key>}}`** = task values (inter-task channel), set via **`dbutils.jobs.taskValues.set()`**
- `{{tasks.<name>.result_state}}` → success/failed/canceled/timedout
- `{{task.execution_count}}` **includes retries**
- ⚠️ ⭐ **Only work in job/task CONFIG fields — not inside notebooks/queries**
- ⚠️ ⭐⭐ **Syntax errors are SILENTLY treated as literal strings**

## Monitoring & repair

- ⭐ **Graph view = dependencies/blockers · Timeline view = slow tasks & overlap · Matrix view = historical per-task (green/red)**
- ⭐⭐ **Job success determined by LEAF TASKS** → hence **"Succeeded with failures"**
- Statuses: Succeeded · **Succeeded with failures** · Failed · Skipped · Timed Out · Canceled (+ `Upstream failed`, `Excluded`)
- ⭐ **Repair reruns unsuccessful tasks + dependents; successful tasks are NOT rerun**
- ⭐ **Retries = automatic · Repair = manual after fixing the cause**
- ⚠️ **Repair needs 2+ tasks**; **creates a new job cluster**; **reruns from the beginning → be idempotent**

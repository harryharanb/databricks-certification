# 9.1 — Job repairs and parameter overrides

> **Objective:** "Analyze the errors and remediate the failed job runs with **job repairs and parameter overrides**."

🔗 Repair-run mechanics are unchanged → [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md): reruns only unsuccessful tasks plus their dependents, requires 2+ tasks, creates a new job cluster, and **reruns tasks from the beginning** so they must be idempotent.

⭐ **What's new is `parameter overrides` — repairing with *different* inputs.**

---

## Why override on repair ⭐

A plain repair replays the task exactly as it ran. But most failures aren't transient — the inputs were wrong:

| Failure | Plain repair | ⭐ Repair with override |
|---|---|---|
| Transient (network, cluster) | ✅ Works | Unnecessary |
| ⭐ **Wrong date processed** | ⚠️ Fails identically | ⭐ **Override the date** |
| ⭐ **Bad source path** | ⚠️ Fails identically | ⭐ **Override the path** |
| Upstream not ready | ⚠️ Fails identically | Fix upstream, then plain repair |
| ⭐ **Needs a full refresh** | ⚠️ Runs incrementally again | ⭐ **Override the mode flag** |

⭐⭐ **The distinction: a plain repair assumes the *environment* was wrong; an override assumes the *inputs* were.** Repeating a run that failed on a bad parameter just fails again.

---

## How

**UI:** on a failed run → **Repair run** → edit parameters in the dialog before confirming.

**API:**
```bash
curl -X POST .../api/2.2/jobs/runs/repair \
  -d '{
    "run_id": 123456,
    "rerun_all_failed_tasks": true,
    "job_parameters": { "process_date": "2026-03-15", "full_refresh": "true" }
  }'
```

**CLI:**
```bash
databricks jobs repair-run <run-id> --rerun-all-failed-tasks
```

⚠️ **Verify flags with `--help`** — CLI signatures changed across versions.

---

## Backfills ⭐

The same mechanism does controlled backfills without touching the job definition:

```python
from databricks.sdk import WorkspaceClient
w = WorkspaceClient()

for day in ["2026-03-01", "2026-03-02", "2026-03-03"]:
    w.jobs.run_now(job_id=JOB_ID, job_parameters={"process_date": day})
```

⭐ **This is why date-driven pipelines should take the date as a *parameter* rather than computing `current_date()` internally.** A parameterized job can be replayed for any day; one that derives its own date can only ever process today.

⭐ Dynamic value references make the default sensible while keeping it overridable:

```yaml
job_parameters:
  - name: process_date
    default: "{{job.start_time.iso_date}}"    # ⭐ today by default, overridable
```

> [`../../de-associate/04-lakeflow-jobs/07-parameters.md`](../../de-associate/04-lakeflow-jobs/07-parameters.md)

---

## ⚠️ Idempotency, again

A repair **reruns the task from the beginning**. If the failed task had partially written data, the repair adds to it.

| Write pattern | Safe to repair? |
|---|---|
| `overwrite` / `MERGE` | ✅ |
| Auto Loader / `COPY INTO` | ✅ Exactly-once by design |
| ⚠️ **`append` without dedup** | ⚠️ **Duplicates** |
| ⚠️ External side effects (emails, webhooks) | ⚠️ **Repeats them** |

⭐ **Design for repair up front** — `overwrite`/`MERGE` over `append`, and `max_retries: 0` on anything non-idempotent.

> [`../01-python-and-testing/06-compute-configs.md`](../01-python-and-testing/06-compute-configs.md)

---

## Diagnose before repairing ⭐

```
1. Which task failed?              → Jobs UI graph view
2. Is it failing repeatedly?       → matrix view, or system.lakeflow
3. What was the error?             → task output, driver logs
4. Pipeline task?                  → ⭐ event log
5. Execution problem (skew/spill)? → Spark UI, or query profile on serverless
6. Then repair — with an override if the inputs were wrong
```

⚠️ **A repair without diagnosis is a guess** that costs a full cluster start.

> [`../05-monitoring-alerting/02-pipeline-event-logs.md`](../05-monitoring-alerting/02-pipeline-event-logs.md)

---

## 🔑 Remember

- 🔗 Repair reruns **unsuccessful tasks + dependents**; successful tasks are **not** rerun
- ⭐⭐ **Parameter overrides repair with *different inputs*** — for wrong dates, bad paths, or forcing a full refresh
- ⭐ **A plain repair assumes the environment was wrong; an override assumes the inputs were**
- API: **`/jobs/runs/repair`** with **`job_parameters`**
- ⭐ **Parameterize the date; never compute `current_date()` internally** — otherwise backfills are impossible
- ⭐ Use **`{{job.start_time.iso_date}}`** as an overridable default
- ⚠️ **Repairs rerun from the beginning** — `overwrite`/`MERGE` over `append`; `max_retries: 0` for non-idempotent tasks
- ⚠️ **Diagnose first** — a repair without diagnosis is an expensive guess

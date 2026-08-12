# 5.3 — REST API and CLI for monitoring

> **Objectives:** "Use the **Databricks REST APIs/Databricks CLI** for monitoring jobs and pipelines." · "Create and Automate ETL workloads using Jobs via **UI/APIs/CLI**."

🔗 The Jobs UI (graph/timeline/matrix views, statuses, repair) is unchanged → [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md). This is the **programmatic** equivalent.

---

## Why programmatic ⭐

| The UI is right for | The API/CLI is right for |
|---|---|
| Investigating one run | ⭐ **Monitoring across many jobs** |
| Ad hoc inspection | ⭐ **Scheduled health checks** |
| Manual repair | ⭐ **Automated remediation** |
| Visual dependency tracing | ⭐ **Feeding an external dashboard or pager** |

⭐ **And a third option that beats both for trends: system tables.** `system.lakeflow.job_run_timeline` gives history in SQL without pagination → [`01-system-tables.md`](01-system-tables.md).

---

## CLI ⭐

```bash
# Jobs
databricks jobs list --output json
databricks jobs get <job-id>
databricks jobs list-runs --job-id <id> --limit 25
databricks jobs get-run <run-id>
databricks jobs get-run-output <run-id>

# Runs
databricks jobs run-now <job-id>
databricks jobs cancel-run <run-id>
databricks jobs repair-run <run-id> --rerun-all-failed-tasks

# Pipelines
databricks pipelines list-pipelines
databricks pipelines get <pipeline-id>
databricks pipelines list-pipeline-events <pipeline-id>
databricks pipelines start-update <pipeline-id>
databricks pipelines stop <pipeline-id>
```

⭐ **`-o json` on any command** makes it scriptable — pipe into `jq` or Python.

⚠️ **Commands vary by CLI version.** Verify with `databricks <group> --help` rather than trusting a remembered signature; the CLI moved fast between 0.2xx and 1.x.

---

## REST API

| Endpoint | Purpose |
|---|---|
| `GET /api/2.2/jobs/list` | List jobs |
| `GET /api/2.2/jobs/runs/list` | ⭐ Filter by job, state, time |
| `GET /api/2.2/jobs/runs/get` | One run, all tasks |
| `POST /api/2.2/jobs/runs/repair` | ⭐ Repair with **parameter overrides** |
| `GET /api/2.0/pipelines/{id}/events` | ⭐ Pipeline events |
| `POST /api/2.0/pipelines/{id}/updates` | Start an update |

⭐ **Authenticate with OAuth**, ideally workload identity federation — never a PAT in a monitoring script, which is exactly the long-lived-credential-in-CI anti-pattern.

> [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md)

---

## A health check ⭐

```python
from databricks.sdk import WorkspaceClient
from datetime import datetime, timedelta, timezone

w = WorkspaceClient()          # ⭐ picks up unified auth automatically
since = datetime.now(timezone.utc) - timedelta(hours=24)

failures = []
for job in w.jobs.list():
    for run in w.jobs.list_runs(job_id=job.job_id, limit=25):
        if run.state and run.state.result_state == "FAILED":
            failures.append((job.settings.name, run.run_id))

for name, run_id in failures:
    print(f"FAILED  {name}  run {run_id}")
```

⭐ **The SDK is usually better than raw REST** — it handles pagination, retries and auth. `WorkspaceClient()` with no arguments picks up whatever the environment provides.

---

## Choosing a monitoring surface ⭐

| Need | Use |
|---|---|
| Why did *this* run fail? | **Jobs UI** — graph view |
| Is *this* task degrading? | **Jobs UI** — matrix view |
| ⭐ Which jobs failed **account-wide** last night? | ⭐ **System tables** or the API |
| ⭐ Trend runtimes over months | ⭐ **`system.lakeflow.job_run_timeline`** |
| Alert an external pager | ⭐ **API/SDK** in a scheduled job |
| Pipeline data quality trends | ⭐ **Event log** |
| Automated repair after a known transient failure | ⭐ **API** — `runs/repair` |

⚠️ **Don't build in the API what system tables already answer.** Paginating the runs API to compute a 30-day average is a SQL query in `system.lakeflow.job_run_timeline`.

---

## 🔑 Remember

- ⭐ **UI for one run; API/CLI for many; system tables for trends**
- CLI: **`jobs list-runs`, `jobs get-run`, `jobs repair-run`, `pipelines list-pipeline-events`**
- ⭐ **`-o json`** makes any command scriptable
- REST: **`/jobs/runs/list`**, **`/jobs/runs/repair`** (⭐ supports **parameter overrides**), **`/pipelines/{id}/events`**
- ⭐ **Use the SDK over raw REST** — pagination, retries and auth handled
- ⭐ **Authenticate with OAuth / workload identity federation** — never a PAT in a monitoring script
- ⚠️ **Verify CLI syntax with `--help`** — commands changed between major versions
- ⚠️ **Prefer system tables over API pagination** for anything historical

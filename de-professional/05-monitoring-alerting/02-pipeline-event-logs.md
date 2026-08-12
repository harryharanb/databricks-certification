# 5.2 — Pipeline event logs ⭐⭐

> **Objectives:** "Use **Lakeflow Spark Declarative Pipelines Event Logs** to monitor pipelines." *(§5)* · "Use Lakeflow Spark Declarative Pipelines event logs and the Spark UI to **debug** Lakeflow Spark Declarative Pipelines and Spark pipelines." *(§9)*
>
> Source: [Pipeline event log](https://docs.databricks.com/aws/en/ldp/monitor-event-logs)

⚠️ Entirely new. It's the pipeline equivalent of the Spark UI — but **queryable in SQL**, which makes it far more useful for trend analysis.

---

## Where it lives ⭐

> Stored as a **hidden Delta table** in the pipeline's default catalog and schema, named **`event_log_{pipeline_id}`** with dashes replaced by underscores.

```sql
-- default (hidden) location
SELECT * FROM event_log(<pipeline_id>);

-- published location
SELECT * FROM <catalog>.<schema>.<event_log_table>;
```

⭐ **Publish it to a visible location** via pipeline Advanced settings (catalog, schema, table name) so it can be queried, dashboarded and alerted on like any table.

⭐ **Databricks recommends creating a VIEW over the event log before granting access** — reading it directly exposes schema metadata you may not want shared.

⚠️ **"Do not delete the event log or the parent catalog or schema where the event log is published. Deleting the event log might result in your pipeline failing to update during future runs."** It's operational state, not just a log.

---

## Event types ⭐

| `event_type` | Contains |
|---|---|
| ⭐ **`flow_progress`** | **Flow metrics and data quality results** |
| ⭐ **`update_progress`** | Run state transitions — `COMPLETED`, `FAILED`, `CANCELED` |
| ⭐ **`flow_definition`** | **Input/output datasets — lineage** |
| **`operation_progress`** | Auto Loader file processing (`LISTING`, `BACKFILL`) |
| **`stream_progress`** | Streaming metrics, like Structured Streaming's |
| **`user_action`** | `START`, `CREATE`, etc. |
| **`runtime_details`** | DBR version |
| **`autoscale`** | Cluster resize requests (classic compute) |
| **`cluster_resources`** | Task slots and executor metrics |

---

## Data quality metrics ⭐⭐

Expectation results live in **`details:flow_progress.data_quality`**:

| Field | Meaning |
|---|---|
| ⭐ **`passed_records`** | Met the expectation |
| ⭐ **`failed_records`** | Violated it |
| ⭐ **`dropped_records`** | Excluded from output |

Per-expectation detail is in **`details:flow_progress.data_quality.expectations`**.

```sql
SELECT
  timestamp,
  details:flow_progress.status_name                    AS status,
  details:flow_progress.data_quality.dropped_records   AS dropped,
  details:flow_progress.data_quality.passed_records    AS passed
FROM event_log(<pipeline_id>)
WHERE event_type = 'flow_progress'
ORDER BY timestamp DESC;
```

⭐⭐ **This is how expectation metrics become actionable.** The pipeline UI shows the current run; the event log lets you trend quality over weeks and **alert on a threshold** → [`04-sql-alerts.md`](04-sql-alerts.md).

---

## Debugging with it ⭐

| Question | Query |
|---|---|
| **How long did runs take, and did they fail?** | `event_type IN ('create_update','update_progress')` |
| ⭐ **Why is my materialized view doing a full recompute?** | ⭐ **`planning_information`** in flow events — shows `maintenance_type` selection |
| **Which expectations fail most?** | Explode the expectations array, aggregate by name |
| **What depends on what?** | `flow_definition.output_dataset` and `input_datasets` |
| **Is Auto Loader still listing?** | `operation_progress` — `LISTING` vs. `BACKFILL` |

⭐⭐ **`planning_information` answers the question the deep dive on materialized views had to leave open:** *why did this refresh recompute everything?* The event log records which maintenance type Enzyme chose and why — the only place that decision is visible.

> [`../../deep-dives/01-mv-incremental-refresh.md`](../../deep-dives/01-mv-incremental-refresh.md)

---

## Event log vs. the other tools ⭐

| Tool | Scope | Use for |
|---|---|---|
| ⭐ **Pipeline event log** | One pipeline, full history | **Quality trends, lineage, refresh decisions** |
| **Spark UI** | One run's execution | ⚠️ Skew, spill, shuffle — ⚠️ **not on serverless** |
| **Jobs UI (graph/timeline/matrix)** | Jobs, not pipelines | Task dependencies, per-task history |
| ⭐ **System tables** | The whole account | **Cross-pipeline cost and reliability** |

⭐ **Reach for the event log first for pipeline problems** — it's queryable, retained, and covers things the Spark UI never sees, like which expectations dropped records. Drop to the Spark UI when the problem is execution-level (skew, spill).

> [`../../de-associate/06-troubleshooting/02-spark-ui.md`](../../de-associate/06-troubleshooting/02-spark-ui.md)

---

## Event hooks

**Event hooks** define custom actions in response to specific events — for example calling a webhook when an update fails.

---

## 🔑 Remember

- ⭐ A **hidden Delta table** named **`event_log_{pipeline_id}`**; query with **`event_log(<pipeline_id>)`**
- ⭐ **Publish it** to a visible catalog/schema to dashboard and alert on it
- ⭐ **Create a VIEW before granting access** — direct access exposes schema metadata
- ⚠️ **Never delete the event log** — the pipeline may fail to update
- ⭐ Key types: **`flow_progress`** (metrics + quality) · **`update_progress`** (state) · **`flow_definition`** (lineage)
- ⭐⭐ Quality metrics at **`details:flow_progress.data_quality`** — **`passed` / `failed` / `dropped_records`**
- ⭐⭐ **`planning_information`** explains **why a materialized view chose full vs. incremental refresh**
- ⭐ **Event log for pipeline problems; Spark UI for execution problems** — and the Spark UI doesn't exist on serverless
- **Event hooks** trigger custom actions on events

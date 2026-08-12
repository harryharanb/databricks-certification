# §5 — Monitoring and Alerting

> ⭐ **Mostly new.** Four of six objectives.

## Official objectives

**Monitoring**
1. ⭐⭐ "Use **system tables** for observability over resource utilization, cost, auditing and workload monitoring."
2. 🔗 "Use **Query Profiler UI and Spark UI** to monitor workloads."
3. ⭐ "Use the **Databricks REST APIs/Databricks CLI** for monitoring jobs and pipelines."
4. ⭐⭐ "Use **Lakeflow Spark Declarative Pipelines Event Logs** to monitor pipelines."

**Alerting**
5. ⭐ "Use **SQL Alerts** to monitor data quality."
6. 🔗 "Use the **Lakeflow Jobs UI and Jobs API** to set up notifications for job status and performance issues."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | System tables ⭐⭐ | [`01-system-tables.md`](01-system-tables.md) |
| 2 | Pipeline event logs ⭐⭐ | [`02-pipeline-event-logs.md`](02-pipeline-event-logs.md) |
| 3 | REST API and CLI | [`03-rest-api-cli.md`](03-rest-api-cli.md) |
| 4 | SQL Alerts ⭐ | [`04-sql-alerts.md`](04-sql-alerts.md) |

## 🔗 Already covered

| Topic | Where |
|---|---|
| Spark UI — stages, skew, spill, the diagnostic workflow | [`../../de-associate/06-troubleshooting/02-spark-ui.md`](../../de-associate/06-troubleshooting/02-spark-ui.md) |
| Jobs UI — graph/timeline/matrix views, statuses | [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md) |
| Job notifications and duration thresholds | [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md) |

## The shape of the section ⭐

The Associate's monitoring is **per-run and visual** — open a job, look at the graph. The Professional's is **queryable and account-wide**:

| Question | Associate answer | ⭐ Professional answer |
|---|---|---|
| Did this run fail? | Jobs UI | Same |
| Is this task degrading? | Matrix view | Same, or `system.lakeflow` |
| ⭐ **What failed account-wide last night?** | — | **System tables / API** |
| ⭐ **Which expectations drop the most records?** | — | **Pipeline event log** |
| ⭐ **Is the data wrong even though the job passed?** | — | **SQL Alert** |
| ⭐ **What did each workload cost?** | — | **`system.billing.usage`** |

⭐⭐ **Choosing the right surface is the skill.** Four tools overlap; each answers questions the others can't:

- **Spark UI** — one run's *execution* (skew, spill) · ⚠️ **not available on serverless**
- **Pipeline event log** — one pipeline's *history and quality*, queryable
- **System tables** — the *whole account*, in SQL
- **SQL Alerts** — *correctness*, not liveness

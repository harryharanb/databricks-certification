# 5.4 — SQL Alerts for data quality ⭐

> **Objectives:** "Use **SQL Alerts** to monitor data quality." · 🔗 "Use the Lakeflow Jobs UI and Jobs API to set up notifications for job status and performance issues."

⭐ **The distinction that matters:** job notifications tell you a **pipeline failed**. SQL Alerts tell you the pipeline **succeeded and produced wrong data** — the failure mode nobody notices for a week.

---

## How they work

A SQL Alert is a **query + condition + schedule + destination**:

```
   QUERY  ──► runs on a schedule
      │
      ▼
   CONDITION  (e.g. value > threshold)
      │
      ├─ met     ──► TRIGGERED ──► notify
      └─ not met ──► OK
```

The query runs on a **SQL warehouse**; the condition evaluates a column of the result.

---

## Data quality patterns ⭐

**Quarantine growing:**
```sql
SELECT count(*) AS quarantined
FROM main.silver.quarantine_orders
WHERE _quarantined_at >= current_timestamp() - INTERVAL 1 HOUR;
```
→ alert when `quarantined > 0`. Pairs with [`../03-transformation/02-quarantine.md`](../03-transformation/02-quarantine.md) — ⭐ **this is what stops a quarantine table being a silent drop.**

**Expectation failures, from the event log:**
```sql
SELECT sum(details:flow_progress.data_quality.dropped_records) AS dropped
FROM main.ops.pipeline_event_log
WHERE event_type = 'flow_progress'
  AND timestamp >= current_timestamp() - INTERVAL 1 HOUR;
```
→ [`02-pipeline-event-logs.md`](02-pipeline-event-logs.md)

**Freshness — the one nobody sets up:**
```sql
SELECT timestampdiff(HOUR, max(_ingested_at), current_timestamp()) AS hours_stale
FROM main.silver.orders;
```
⭐ **A job that succeeds while ingesting nothing looks perfectly healthy.** Freshness is often the only signal that upstream has gone quiet.

**Volume anomaly:**
```sql
WITH today AS (
  SELECT count(*) AS n FROM main.silver.orders
  WHERE order_date = current_date()
),
baseline AS (
  SELECT avg(n) AS avg_n FROM (
    SELECT count(*) AS n FROM main.silver.orders
    WHERE order_date BETWEEN current_date() - 8 AND current_date() - 1
    GROUP BY order_date)
)
SELECT today.n / nullif(baseline.avg_n, 0) AS ratio FROM today, baseline;
```
→ alert when `ratio < 0.5` or `> 2.0`.

**Referential integrity** — ⭐ because `FOREIGN KEY` constraints are **informational only and not enforced**:
```sql
SELECT count(*) AS orphans
FROM main.silver.orders o
LEFT ANTI JOIN main.silver.customers c ON o.customer_id = c.customer_id;
```

> [`../../de-associate/03-transformation/08-data-quality.md`](../../de-associate/03-transformation/08-data-quality.md)

---

## SQL Alerts vs. the alternatives ⭐

| Mechanism | Fires when | Catches |
|---|---|---|
| **Job notifications** | A run **fails** | Crashes, timeouts |
| **Duration thresholds** | A task runs long | Degradation |
| **Expectations** (`expect_or_fail`) | A record violates a rule | Bad data, **at write time** |
| ⭐ **SQL Alerts** | A **query result** meets a condition | ⭐ **Bad data after the fact, staleness, volume anomalies, referential breaks** |

⭐⭐ **Expectations and SQL Alerts are complementary, not alternatives.** Expectations act **inside** the pipeline, per record, and can drop or fail. SQL Alerts act **outside**, on the result, and catch what no per-record rule could — *"we got 40% of yesterday's volume"* is not a property of any single row.

---

## Design notes ⚠️

| Point | Why |
|---|---|
| ⭐ **Alert on rate of change, not just absolutes** | A fixed threshold is either noisy or useless as volume grows |
| ⭐ **Every alert needs an owner and a runbook** | An alert nobody acts on trains people to ignore alerts |
| **Warehouse cost** | Alerts consume a SQL warehouse on every run — serverless starts in seconds and scales down |
| ⚠️ **Match schedule to data cadence** | Alerting every 5 minutes on an hourly pipeline produces 11 false negatives per hour |
| **Use `nullif` for ratios** | Division by zero on an empty baseline |

---

## 🔑 Remember

- ⭐⭐ **Job notifications catch failures; SQL Alerts catch a pipeline that succeeded with wrong data**
- An alert = **query + condition + schedule + destination**, running on a **SQL warehouse**
- ⭐ Patterns: **quarantine growth · expectation failures · freshness · volume anomaly · referential integrity**
- ⭐ **Freshness alerts catch the silent failure** — a job that succeeds while ingesting nothing
- ⭐ **Referential integrity needs an alert because `FOREIGN KEY` is informational only**
- ⭐⭐ **Expectations act inside the pipeline per record; SQL Alerts act outside on the result** — complementary
- ⚠️ **Alert on rate of change**, give every alert an **owner**, and **match the schedule to the data cadence**

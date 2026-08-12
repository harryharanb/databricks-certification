# 5.1 — System tables ⭐⭐

> **Objective:** "Use **system tables** for observability over **resource utilization, cost, auditing and workload monitoring**."
>
> Source: [System tables](https://docs.databricks.com/aws/en/admin/system-tables/)

The Associate mentions `system.billing.usage` in passing. The Professional treats system tables as **the** observability layer.

---

## What they are

> Databricks-hosted **analytical repositories** containing operational account data, in the **`system` catalog**.

⭐ **50+ tables** covering cost, security events, compute performance, and data/AI workloads. They're queryable Delta tables — you can join, aggregate, and build dashboards and alerts on them.

⚠️ "Databricks **highly discourages** you from moving this data outside the platform because it can expose sensitive data and put your deployment at risk."

---

## The schemas ⭐

| Schema | Key tables | For |
|---|---|---|
| ⭐ **`billing`** | `usage`, `list_prices` | **Cost** |
| ⭐ **`access`** | `audit`, `table_lineage`, `column_lineage` | **Auditing and lineage** |
| ⭐ **`compute`** | `warehouses`, `warehouse_events`, `node_timeline` | **Resource utilization** |
| ⭐ **`lakeflow`** | `jobs`, `job_run_timeline`, `pipelines` | **Workload monitoring** |
| ⭐ **`query`** | `history` | Query performance |
| `data_classification` | `results` | Sensitive-data tagging |
| `tags` | `governed_tags` | ABAC tags |
| `mlflow`, `serving` | experiments, endpoint usage | ML |

⭐⭐ **Those four map exactly onto the objective's four words:** `billing` → cost · `access` → auditing · `compute` → resource utilization · `lakeflow` → workload monitoring.

---

## Requirements ⚠️

| Requirement | Detail |
|---|---|
| ⭐ **Unity Catalog** | Workspace must be UC-enabled |
| **Privilege model** | Metastore requires **UC Privilege Model Version 1.0** |
| ⭐ **Access point** | Only reachable **from UC-enabled workspaces** — though the data covers **all regional workspaces** |
| Region | Limited availability in AWS GovCloud |

⭐ **The scope point matters:** you query from one workspace and see the whole region's account activity. That's what makes them an account-level observability layer rather than a per-workspace one.

---

## Access control ⭐

Account and metastore admins have access by default. Everyone else needs the **standard three-level chain**:

```sql
GRANT USE CATALOG ON CATALOG system            TO `data-ops`;
GRANT USE SCHEMA  ON SCHEMA  system.lakeflow   TO `data-ops`;
GRANT SELECT      ON SCHEMA  system.lakeflow   TO `data-ops`;
```

⭐ System tables are ordinary UC securables — same `USE CATALOG` → `USE SCHEMA` → `SELECT` requirement as anything else.

> [`../../de-associate/07-governance/03-security-hierarchy.md`](../../de-associate/07-governance/03-security-hierarchy.md)

---

## Retention ⭐

| Table | Retention |
|---|---|
| ⭐ **Most tables** | **365 days** free |
| ⚠️ **`compute.node_timeline`** | **90 days** |
| MLflow tables | 180 days |
| `serving.endpoint_usage` | 90 days |
| Some | Indefinite |

⚠️ **`node_timeline` at 90 days is the one to watch** — it's the finest-grained utilization data and expires first. Year-over-year capacity analysis needs it captured separately.

Data lives in a Databricks-hosted account **in the same region as your metastore**, delivered via OpenSharing.

---

## Practical queries ⭐

**Cost by workload:**
```sql
SELECT usage_metadata.job_id, sku_name,
       sum(usage_quantity) AS dbus
FROM system.billing.usage
WHERE usage_date >= current_date() - INTERVAL 30 DAYS
GROUP BY 1, 2 ORDER BY dbus DESC;
```

⚠️ **Up to a 24-hour delay** before usage appears — don't build a real-time cost alert on it.

**Job reliability:**
```sql
SELECT job_id,
       count(*)                                             AS runs,
       sum(CASE WHEN result_state = 'FAILED' THEN 1 END)    AS failures,
       avg(unix_timestamp(period_end_time) - unix_timestamp(period_start_time)) AS avg_secs
FROM system.lakeflow.job_run_timeline
WHERE period_start_time >= current_date() - INTERVAL 7 DAYS
GROUP BY job_id;
```

⭐ **This is the objective's "compare current execution times against historical baselines" — at account scale.** The Jobs UI matrix view shows one job; this shows every job, queryable and alertable.

**Audit:**
```sql
SELECT event_time, user_identity.email, action_name, request_params
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND action_name IN ('deleteTable', 'updatePermissions')
  AND event_date >= current_date() - INTERVAL 7 DAYS;
```

---

## Streaming from system tables

Supported on **DBR 16.4+**. ⭐ Set **`skipChangeCommits = true`** for stability, and monitor lag — queries lagging beyond the **7-day time-travel retention** will fail.

⭐ Note the reappearance of `skipChangeCommits`: system tables aren't append-only, so a stream over them hits the same constraint as any mutable Delta source.

---

## 🔑 Remember

- ⭐ **50+ tables in the `system` catalog** — cost, security, compute, workloads
- ⭐⭐ Four schemas map to the objective: **`billing`** (cost) · **`access`** (audit/lineage) · **`compute`** (utilization) · **`lakeflow`** (workloads)
- ⚠️ Requires **Unity Catalog** and **Privilege Model 1.0**; queryable only from UC-enabled workspaces, but ⭐ **covers all regional workspaces**
- ⭐ Access needs the normal **`USE CATALOG` + `USE SCHEMA` + `SELECT`** chain
- ⭐ **365-day retention** for most; ⚠️ **`node_timeline` only 90 days**
- ⚠️ **`billing.usage` has up to 24 hours of delay**
- ⭐ **`lakeflow.job_run_timeline`** gives historical baselines **across every job**, not one at a time
- Streaming needs **DBR 16.4+** and ⭐ **`skipChangeCommits = true`**
- ⚠️ Databricks **discourages exporting** system table data

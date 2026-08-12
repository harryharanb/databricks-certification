# §9 — Debugging and Deploying

> Partial overlap. One new topic; the rest links back — but the **combination** is new.

## Official objectives

**Debugging and Troubleshooting**
1. 🔗 / ⭐ "Identify pertinent diagnostic information using **Spark UI, cluster logs, system tables, and query profiles** to troubleshoot errors."
2. 🔗 / ⭐ "Analyze the errors and remediate the failed job runs with **job repairs and parameter overrides**."
3. ⭐ "Use **Lakeflow Spark Declarative Pipelines event logs** and the Spark UI to debug pipelines and Spark pipelines."

**Deploying CI/CD**
4. 🔗 "Build and deploy Databricks resources using **Declarative Automation Bundles**."
5. 🔗 "Configure and integrate with **Git-based CI/CD workflows** Databricks Git folders for notebook and code deployment."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Repairs and parameter overrides ⭐ | [`01-repairs-overrides.md`](01-repairs-overrides.md) |

Objective 3 is covered in §5 → [`../05-monitoring-alerting/02-pipeline-event-logs.md`](../05-monitoring-alerting/02-pipeline-event-logs.md) (it's the same event log, used for debugging rather than monitoring).

## 🔗 Already covered

| Topic | Where |
|---|---|
| **Spark UI** — the 5-step workflow, skew/spill/shuffle | [`../../de-associate/06-troubleshooting/02-spark-ui.md`](../../de-associate/06-troubleshooting/02-spark-ui.md), [`03-skew-shuffle-spill.md`](../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md) |
| **Cluster logs**, startup failures, library conflicts, OOM | [`../../de-associate/06-troubleshooting/06-cluster-diagnostics.md`](../../de-associate/06-troubleshooting/06-cluster-diagnostics.md) |
| **Job repairs** — what reruns, idempotency | [`../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../../de-associate/04-lakeflow-jobs/08-monitoring-repair.md) |
| **Bundles** — `databricks.yml`, targets, modes, CLI | [`../../de-associate/05-cicd/`](../../de-associate/05-cicd/) |
| **Git folders** and CI/CD workflow | [`../../de-associate/05-cicd/01-git-folders.md`](../../de-associate/05-cicd/01-git-folders.md), [`07-cicd-workflow.md`](../../de-associate/05-cicd/07-cicd-workflow.md) |

⭐ New within objective 1: **system tables** ([`../05-monitoring-alerting/01-system-tables.md`](../05-monitoring-alerting/01-system-tables.md)) and the **query profile** ([`../06-cost-performance/04-query-profile.md`](../06-cost-performance/04-query-profile.md)).

## ⭐ What's actually new: choosing the tool

Every individual tool is Associate material. What the Professional adds is **five diagnostic surfaces and the judgement to pick between them**:

| Symptom | Tool |
|---|---|
| A task failed — which one, and what blocked it? | **Jobs UI** — graph view |
| Is this task degrading over time? | **Jobs UI** — matrix view, or ⭐ `system.lakeflow` |
| Cluster won't start / library conflict / OOM | **Cluster logs** |
| One task far slower than its peers | **Spark UI** — max vs. median task time |
| ⚠️ Same, **on serverless** | ⭐ **Query profile** — ⚠️ **there is no Spark UI** |
| Pipeline dropping records | ⭐ **Event log** — `data_quality` metrics |
| ⭐ Why did my MV do a full recompute? | ⭐ **Event log** — `planning_information` |
| Query reading far too much data | ⭐ **Query profile** — files pruned vs. read |
| What failed account-wide last night? | ⭐ **System tables** |

⭐⭐ **The serverless row is the one to internalise.** No Spark UI, no Spark logs — the query profile and the event log are all you have.

## Diagnostic order

```
1. WHICH component failed?     Jobs UI / event log
2. WHAT was the error?         task output, driver logs
3. WHY?                        Spark UI or query profile
4. Is it a PATTERN?            matrix view / system tables
5. Remediate                   repair, with parameter overrides if
                               the inputs were wrong
```

⚠️ **Jumping to step 5 without steps 1–4 is a guess** that costs a cluster start.

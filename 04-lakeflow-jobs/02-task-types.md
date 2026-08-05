# 4.2 — Task Types

> **Objective:** Configure **common tasks (notebook, SQL query, dashboard, and pipeline tasks)** and their dependencies using Lakeflow Jobs and its DAG-based task graph.

The objective names **four task types explicitly**. Those four are the priority; the rest are context.

---

## The four named in the objective ⭐

| Task type | What it runs |
|---|---|
| ⭐ **Notebook** | A Databricks notebook. Parameters passed via **`dbutils.widgets`** |
| ⭐ **SQL** | A SQL query, or a SQL file/alert/dashboard — runs on a **SQL warehouse** |
| ⭐ **Dashboard** | Refreshes a dashboard so downstream consumers see current data |
| ⭐ **Pipeline** | Triggers an update of a **Lakeflow Spark Declarative Pipeline** (formerly DLT) |

> **The canonical medallion job:** an *ingestion/pipeline* task → *notebook* transformation tasks → a *dashboard* refresh at the end. If a scenario describes "refresh the BI dashboard after the ETL finishes," that's a **dashboard task** depending on upstream tasks.

---

## The full catalogue

Databricks supports **18+ task types**, grouped:

| Group | Task types |
|---|---|
| **Code execution** | ⭐ **Notebook** · Python script · Python wheel · ⭐ **SQL** · JAR · Spark Submit |
| **Data workflows** | Visual data prep · ⭐ **Pipeline** · Database Table Sync · Ingestion pipeline |
| **Integration** | Clean Room notebook · dbt · dbt platform |
| **Business intelligence** | ⭐ **Dashboards** · Power BI |
| ⭐ **Control flow** | **Run Job** · **If/else** · **For each** |
| **Alerts & monitoring** | SQL Alert |

### Control-flow tasks are tasks too ⭐

This is worth internalizing: **branching and looping are implemented as task types**, not as separate job settings.

| Task | Purpose |
|---|---|
| **If/else condition** | ⭐ **Branching** — run different paths based on a boolean expression |
| **For each** | ⭐ **Looping** — run a nested task once per item |
| **Run Job** | Call **another job** as a task — enables modular, reusable job composition |

> **`Run Job`** is how you build parent/child job hierarchies — a common answer for "reuse this workflow across several pipelines."

Details in `04-control-flow.md`.

---

## Configuring a task

**Creating:** Jobs & Pipelines → select the job → **Tasks** tab → click the task type button or **Add task**.

**Cloning:** tasks can be **cloned** to duplicate configuration *and upstream dependencies* without manual reconfiguration.

Each task type has **dynamic configuration options** — the form changes based on what you pick.

### Per-task settings ⭐

| Setting | Detail |
|---|---|
| **Dependencies** | Which upstream tasks must run first (→ `03-dependencies-dag.md`) |
| **Compute** | "Each task has an associated compute resource." Serverless configures automatically; classic requires manual configuration |
| ⭐ **Retries** | Maximum retry attempts and the interval between them |
| ⭐ **Timeout** | Maximum completion time; exceeding it sets status **`Timed Out`** |
| **Duration threshold** | Warning when a task exceeds its expected duration |
| **Notifications** | ⭐ **Can be set at the task level or the job level** |
| **Parameters** | Key-value pairs or JSON arrays (→ `07-parameters.md`) |

---

## How parameters reach different task types ⭐

Different task types consume parameters differently:

| Task type | Mechanism |
|---|---|
| ⭐ **Notebook** | **`dbutils.widgets`** |
| **Python script** | Command-line arguments |
| **SQL** | Query parameters |

> ⭐ **Notebook task → `dbutils.widgets`** is the specific pairing most likely to be tested.

---

## 🔑 Remember

- ⭐ The four named task types: **notebook · SQL · dashboard · pipeline**
- **18+ task types** total, across code execution, data workflows, integration, BI, control flow, alerts
- ⭐ **Branching and looping are TASK TYPES**: **If/else condition** and **For each**
- ⭐ **Run Job** task calls another job — modular/reusable orchestration
- **Pipeline task** triggers a **Lakeflow Spark Declarative Pipeline** update
- **Dashboard task** refreshes a dashboard — typically the last task in a medallion job
- **SQL tasks run on a SQL warehouse**
- Tasks can be **cloned** with their upstream dependencies
- Per-task: **dependencies, compute, retries, timeout, duration threshold, notifications, parameters**
- ⭐ **Timeout exceeded → status `Timed Out`**
- ⭐ **Notifications can be set at task OR job level**
- ⭐ **Notebook tasks receive parameters via `dbutils.widgets`**; Python scripts get command-line args

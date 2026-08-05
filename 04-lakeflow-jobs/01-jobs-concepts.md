# 4.1 — Jobs Concepts & Compute

> **Objectives:** orchestration with Lakeflow Jobs · configuring tasks and dependencies.

---

## The three orchestration concepts ⭐

Lakeflow Jobs is "**workflow automation for Databricks, providing orchestration for data processing workloads**." Three concepts:

| Concept | Definition |
|---|---|
| **Job** | The **unit of orchestration** — a collection of tasks with a schedule/trigger and settings |
| **Task** | A **single unit of work** within a job — a notebook, a SQL query, a pipeline, etc. |
| **Trigger** | **What causes the job to run** — a schedule, a file arriving, a table updating, or a manual run |

```
JOB
├── settings (schedule/trigger, notifications, max concurrent runs, tags, permissions)
└── TASKS  (arranged as a DAG)
     ├── task_a  ──┐
     ├── task_b  ──┼──→  task_d  ──→  task_e
     └── task_c  ──┘
```

---

## Job-level settings

| Setting | Detail |
|---|---|
| **Schedule / trigger** | See `05-triggers-schedules.md` |
| ⭐ **Max concurrent runs** | **Default is 1** for all new jobs. Adjust via "Edit concurrent runs." ⚠️ **Runs are skipped when they exceed the configured max concurrency.** |
| ⭐ **Queueing** | **Enabled by default for UI-created jobs** — queues runs for **up to 48 hours** |
| **Duration thresholds** | Warning and timeout parameters; notifications for slow jobs |
| **Streaming backlog thresholds** | Alert on backlog metrics |
| **Job parameters** | Key-value pairs pushed down to tasks (→ `07-parameters.md`) |
| **Tags** | Labels or key-value pairs for **filtering and cluster monitoring/cost attribution** |
| **Git integration** | Source code from a Git repository (→ Domain 5) |
| **Compute** | Serverless, jobs compute, or all-purpose compute |

> ⭐ **The default max concurrent runs of 1 matters.** If a job is scheduled every 5 minutes but takes 8 minutes to run, the overlapping run is **skipped** (or queued) — not run in parallel. Queueing prevents silent loss.

---

## Compute for jobs

| Option | Notes |
|---|---|
| ⭐ **Jobs compute** (classic) | Ephemeral cluster created for the run, terminated after; **cheaper DBU rate than all-purpose** |
| ⭐ **Serverless** | No infrastructure to configure; **all workspace users can use it** — cluster creation permission is **not required** |
| **All-purpose** | ⚠️ Possible, but the **wrong answer for scheduled production work** — expensive |

> "Each task has an associated compute resource that runs the task logic." Tasks in the same job can use **different compute**.

### Serverless jobs ⭐

**Benefits:**
- "Lets you run your job **without configuring and deploying infrastructure**"
- Databricks handles optimization automatically, including ⭐ **autoscaling and Photon**
- "Automatically and continuously optimizes infrastructure, such as **instance types, memory, and processing engines**"
- ⭐ **All workspace users can use it** — no cluster creation permission needed
- **Automatic Databricks Runtime upgrades** to support enhancements

**Requirements:**
- ⭐ **Unity Catalog must be enabled**
- Workloads must support **standard access mode**

**Supported task types:** ⭐ **notebook, Python script, dbt, Python wheel, and JAR** (JAR in public preview)

**Performance modes:**

| Mode | Behavior |
|---|---|
| **Standard performance** | "Uses less compute to reduce costs" — ⭐ **4–6 minute startup latency** |
| **Performance-optimized** | "Starts and runs faster" for time-sensitive workloads |

Both consume identical SKUs but **differ in DBU consumption**.

**Other notes:**
- Startup times may increase for **memory-intensive** workloads
- ⭐ **Auto-optimization includes automatic retries for failed tasks — but you can disable retries for non-idempotent jobs**
- Track cost via the **billable usage system table**, which includes user and workload attributes

> ⚠️ Remember the serverless limitations from Domain 1: no init scripts, no instance pools, no Spark UI, **max runtime 7 days**.

---

## Monitoring & observability

Built-in support for tracking job performance and health — covered in `08-monitoring-repair.md`.

---

## 🔑 Remember

- Three concepts: ⭐ **job (orchestration unit) · task (unit of work) · trigger (what starts it)**
- Tasks form a ⭐ **DAG-based task graph**
- ⭐ **Max concurrent runs defaults to 1**; **runs exceeding max concurrency are SKIPPED**
- ⭐ **Queueing is enabled by default for UI-created jobs**, queuing up to **48 hours**
- **Tags** enable filtering and **cost attribution**
- Compute options: ⭐ **jobs compute (cheap, ephemeral) · serverless · all-purpose (wrong for production)**
- Tasks in one job **can use different compute**
- Serverless jobs: ⭐ **require Unity Catalog + standard access mode**; **no cluster-creation permission needed**
- Serverless supports: ⭐ **notebook, Python script, dbt, Python wheel, JAR (preview)**
- Serverless enables **autoscaling and Photon automatically**
- ⭐ **Standard performance mode has 4–6 minute startup**; performance-optimized starts faster
- ⭐ **Serverless auto-retries failed tasks — disable this for non-idempotent jobs**

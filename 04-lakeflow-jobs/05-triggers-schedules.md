# 4.5 — Triggers & Schedules ⭐

> **Objective:** Implement **job schedules** using Lakeflow Jobs with an understanding of **trigger types (scheduled, file arrival, and table update)**.

Three trigger types are named in the objective; there are **six** in total.

---

## The six trigger types ⭐⭐

| Trigger | Fires when |
|---|---|
| ⭐ **Scheduled (Cron)** | "Triggers a job run based on a **time-based schedule**" |
| ⭐ **Table update** | "Triggers a job run when **source tables are updated**" |
| ⭐ **File arrival** | "Triggers a job run when **new files arrive** in a monitored Unity Catalog storage location" |
| **Model update** *(Beta)* | "When a Unity Catalog model is created, a model version is ready, or a model alias is set" |
| **Continuous** | "To keep the job **always running** — trigger another run whenever a run completes or fails" |
| **Manual (None)** | "Runs are triggered manually with the **Run now** button or programmatically" |

**Configuration path:** Job details pane → **Schedules & Triggers** → select trigger type → configure → save.

### ⭐ Concurrency limits apply to all triggers

- "By default, **only a single run of a job can be active at a time**"
- Concurrent runs can be increased in Advanced settings
- ⚠️ "**Runs are skipped when they exceed the configured max concurrency**"

---

## Scheduled (cron) triggers

Time-based, for recurring work at fixed intervals. Configured in **Schedules & Triggers** with a cron pattern and a **time zone**.

Cron expression format (as seen in materialized view syntax, Domain 3):

```
SCHEDULE CRON '0 30 3 * * ?' AT TIME ZONE 'UTC'
                │  │ │ │ │ │
                │  │ │ │ │ └── day of week
                │  │ │ │ └──── month
                │  │ │ └────── day of month
                │  │ └──────── hour
                │  └────────── minute
                └───────────── second
```

> ⚠️ **Time zone matters** — the classic operational bug is a schedule set in UTC when the business expects local time.

---

## File arrival triggers ⭐

### How they work

Databricks "makes a **best effort to check for new files every minute**," though cloud storage performance may affect this.

> ⭐ **Cost:** file arrival triggers "**do not incur additional costs** other than cloud provider costs associated with **listing files**."

### Requirements ⭐

- ⭐ **Unity Catalog enabled** on the workspace
- A storage location that is a ⭐ **Unity Catalog volume or external location**
- ⭐ **`READ` permission** on the storage location and **`CAN MANAGE`** on the job
- Ideally, **file events enabled** on the external location for best performance

### Behavior

- ⭐ **Recursive** — scans "**all subdirectories** of the configured location"
- Can monitor the **root path or specific subpaths**

### Rate control ⭐

| Setting | Behavior |
|---|---|
| ⭐ **Cooldown** | "Limits the job to **at most one run per this interval**" (e.g. 900 s = 15 min) |
| ⭐ **Debouncing** | "**Waits this long after the most recent file arrives** before starting a run, and **each new arrival resets the timer**" |

> ⭐ **Cooldown vs. debouncing:** cooldown **caps the run rate**; debouncing **waits for the flurry to stop**. Use debouncing when files land in bursts and you want one run per burst.

### Limitations ⚠️

- ⭐ **Only NEW files trigger runs — overwriting an existing file does NOT**
- ⭐ Paths **cannot contain wildcards** or **external tables**
- **Without file events enabled:** ⭐ max **50 jobs per workspace** with triggers on such locations, and storage limited to ⭐ **10,000 files**
- **With file events enabled:** triggers may time out if excessive unrelated file updates occur at the external location's root

---

## Table update triggers ⭐

### How they work

> "A table update trigger **checks for table updates**, and when a table is updated, the job is run."

Enables jobs to run **when new data is ready**, without a continuously running cluster and **without knowing which process updates the table**.

**Cost:** no additional charges beyond cloud provider costs for listing tables and reading storage updates.

### Supported table types ⭐

- ⭐ **Unity Catalog Delta and Iceberg managed tables**
- ⭐ **Unity Catalog external tables backed by Delta Lake**
- ⭐ **Materialized views and streaming tables**
- **Unity Catalog views and metric views** (that depend on supported tables)
- OpenSharing tables/views/metric views *(Beta)*
- System tables *(Beta)*

Monitors data changes such as **updates, merges, and deletes**.

### Trigger conditions ⭐

When monitoring **multiple tables**, choose whether the job fires when:

- ⭐ **ANY table updates**, or
- ⭐ **ALL tables update**

> ⭐ **"All tables" is the dependency-aware option** — use it when a downstream job needs *every* upstream source refreshed before it runs. This is exactly the "pipeline dependencies" case objective 4 asks about.

### Advanced timing ⭐

| Setting | Behavior |
|---|---|
| ⭐ **Minimum time between triggers** | Cooldown after each completed run before evaluating new updates |
| ⭐ **Wait after last change** | Delays execution after an update, **resetting if more changes occur** during the wait |

> "Wait after last change" **handles batched data arrivals** — process the whole batch once all tables have finished updating. When both settings apply, **the system enforces both sequentially**, potentially extending total wait time.

### Requirements & limitations ⚠️

- ⭐ **Maximum 10 tables per trigger**
- Up to **1,000 jobs per trigger** in locations without file events enabled
- ⭐ Users need **`SELECT` privileges** on monitored objects
- ⚠️ Views **cannot depend on `read_files` operations** or **non-Unity Catalog tables**
- **Maximum 10 dependent views** per monitored view

---

## Continuous triggers

Keeps the job **always running** — a new run starts whenever a run completes **or fails**. Enabled in **Advanced settings**.

⭐ Continuous jobs use **exponential backoff** when consecutive failures exceed a threshold (see `04-control-flow.md`).

---

## Comparison table ⭐

| | **Scheduled** | **File arrival** | **Table update** | **Continuous** |
|---|---|---|---|---|
| **Kind** | ⭐ **Time-based** | ⭐ **Data-driven** | ⭐ **Data-driven** | Always-on |
| **Fires on** | Clock | New files in a UC location | Monitored tables change | Previous run ending |
| **Detection** | — | ⭐ Checks **~every minute** | Checks for table updates | Immediate |
| **Requires UC** | No | ⭐ **Yes** | ⭐ **Yes** |  |
| **Permissions** | — | `READ` on location, `CAN MANAGE` on job | ⭐ **`SELECT`** on tables | — |
| **Rate control** | Cron itself | **Cooldown, debouncing** | **Min time between triggers, wait after last change** | — |
| **Key limit** | — | ⭐ **New files only; no wildcards**; 50 jobs / 10,000 files without file events | ⭐ **Max 10 tables per trigger** | — |

---

## 🔑 Remember

- ⭐⭐ **Six triggers: scheduled (cron) · table update · file arrival · model update (beta) · continuous · manual**
- ⭐ **Default: only one run active at a time; excess runs are SKIPPED**
- **File arrival:** ⭐ **checks ~every minute**, **requires UC**, **volume or external location**, **`READ` + `CAN MANAGE`**, **recursive**
- ⭐ **File arrival fires only on NEW files — overwrites do NOT trigger**
- ⭐ **No wildcards or external tables** in file arrival paths
- ⭐ Without file events: **50 jobs per workspace**, **10,000 file** limit
- ⭐ **Cooldown = at most one run per interval** · **Debouncing = wait after the last file, timer resets**
- **Table update:** ⭐ **max 10 tables per trigger**, needs ⭐ **`SELECT`** privileges
- ⭐ Table update supports **UC Delta & Iceberg managed, UC external backed by Delta, materialized views, streaming tables, UC views/metric views**
- ⭐ Multiple tables: fire on **ANY** update or **ALL** updates
- ⭐ **Minimum time between triggers** (cooldown) · **wait after last change** (batch handling, resets)
- Both file arrival and table update triggers are **essentially free** — only cloud listing costs
- **Continuous** restarts on completion **or failure**, with **exponential backoff** on repeated failures

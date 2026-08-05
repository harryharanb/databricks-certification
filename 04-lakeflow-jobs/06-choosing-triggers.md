# 4.6 — Choosing a Trigger: Time-Based vs. Data-Driven ⭐⭐

> **Objective:** **Choose between time-based and data-driven triggers** based on **data availability and pipeline dependencies**.

This is an explicit decision objective — expect at least one scenario question. **This is the file to reread.**

---

## The core distinction ⭐⭐

| | **Time-based** | **Data-driven** |
|---|---|---|
| **Trigger** | ⭐ **Scheduled (cron)** | ⭐ **File arrival**, **table update** |
| **Fires on** | The **clock** | **Actual data changes** |
| **Assumes** | Data *will be* there by time T | Nothing — it **observes** |
| **When data is late** | ⚠️ **Runs anyway on stale/missing data** | ⭐ **Waits** — runs when data actually lands |
| **When data is early** | ⚠️ **Waits until the scheduled time** | ⭐ **Runs immediately** |
| **When no data arrives** | ⚠️ **Runs pointlessly**, burning compute | ⭐ **Doesn't run** — no cost |
| **Coupling to producers** | Requires knowing/guessing their timing | ⭐ **None** — "without knowledge of the processes that update a table" |

> ⭐⭐ **The one-sentence version:** a **time-based** trigger fires whether or not the data is ready; a **data-driven** trigger fires *because* the data is ready.

---

## The two decision criteria named in the objective

### 1. Data availability

| Situation | Trigger |
|---|---|
| Data lands at a **reliable, predictable time** | **Scheduled** is fine |
| Data arrival is ⭐ **irregular, unpredictable, or bursty** | ⭐ **Data-driven** |
| ⭐ **Data may be late** and running on stale data is unacceptable | ⭐ **Data-driven** |
| Data sometimes **doesn't arrive at all** | ⭐ **Data-driven** (avoids empty runs) |
| Freshness matters — process **as soon as it lands** | ⭐ **Data-driven** |
| Business requires a **fixed cadence** regardless (e.g. a daily 6am report) | **Scheduled** |

### 2. Pipeline dependencies

| Situation | Trigger |
|---|---|
| Job depends on ⭐ **upstream tables being refreshed** | ⭐ **Table update trigger** |
| Depends on **several** upstream tables, all of which must be current | ⭐ **Table update with the "ALL tables" condition** |
| Depends on **any one** of several sources | **Table update with "ANY table"** |
| Depends on **files landing** in a UC volume/external location | ⭐ **File arrival trigger** |
| Producer job's timing is **unknown or changes** | ⭐ **Data-driven** — decouples you from it |
| Tasks are in the **same job** | ⚠️ **Not a trigger question** — use **task dependencies (the DAG)** |
| Another **job** must finish first | Use a ⭐ **`Run Job` task**, or a **table update trigger** on its output |

> ⭐ **A trap worth naming:** if the dependency is *within one job*, the answer is **task dependencies in the DAG**, not a trigger. Triggers coordinate **across** jobs and **with external data**.

---

## Decision flow

```
Does the job need to run on a fixed business cadence
(daily report at 6am, monthly close)?
   │
   ├─ YES → SCHEDULED (cron)
   │
   └─ NO → What does it actually wait for?
            │
            ├─ New FILES in a UC volume / external location
            │     → FILE ARRIVAL TRIGGER
            │        • bursty arrivals?      → add DEBOUNCING
            │        • cap the run rate?     → add COOLDOWN
            │
            ├─ Upstream TABLES being updated
            │     → TABLE UPDATE TRIGGER
            │        • needs ALL sources current? → "all tables" condition
            │        • batched updates?           → "wait after last change"
            │        • cap the run rate?          → "minimum time between triggers"
            │
            ├─ Another task in THE SAME job
            │     → TASK DEPENDENCY (not a trigger)
            │
            ├─ Another JOB
            │     → RUN JOB task, or table update trigger on its output
            │
            └─ Must always be running
                  → CONTINUOUS
```

---

## Scenario → answer table ⭐

| Scenario says… | Answer |
|---|---|
| "Files arrive at unpredictable times throughout the day" | ⭐ **File arrival trigger** |
| "Process as soon as new data lands" | ⭐ **File arrival** or **table update** |
| "Run only when upstream tables have been refreshed" | ⭐ **Table update trigger** |
| "Must wait until **all** source tables are updated" | ⭐ **Table update, ALL tables condition** |
| "Updates come in **batches**; process the whole batch once" | ⭐ **Wait after last change** (table) / **debouncing** (file) |
| "Avoid running when there's no new data" | ⭐ **Data-driven trigger** |
| "Don't want a continuously running cluster to poll" | ⭐ **Table update trigger** |
| "Report must be published every morning at 6am" | **Scheduled (cron)** |
| "Limit how often the job can run" | ⭐ **Cooldown / minimum time between triggers** |
| "Job should always be running" | **Continuous** |
| "Task B must follow task A in the same job" | ⚠️ **Task dependency, not a trigger** |
| "Reuse this whole workflow from another job" | **`Run Job` task** |
| "Trigger when a model version is ready" | **Model update trigger (Beta)** |

---

## Cost angle ⭐

Both data-driven triggers are **effectively free**:

- **File arrival:** "do not incur additional costs other than cloud provider costs associated with **listing files**"
- **Table update:** no additional costs beyond cloud provider charges for listing tables and reading storage updates

> ⭐ This kills the intuition that polling must be expensive. **A data-driven trigger is cheaper than an over-frequent schedule**, because the schedule spins up compute on every fire whether or not there's work to do. If a scenario mentions **cost** alongside **irregular data**, data-driven wins on both counts.

---

## Constraints that can force your hand ⚠️

Sometimes the "better" trigger isn't available:

| Constraint | Consequence |
|---|---|
| **No Unity Catalog** | ⚠️ File arrival and table update **both require UC** → fall back to **scheduled** |
| Path needs **wildcards** | ⚠️ **Not supported** by file arrival triggers |
| Source files are **overwritten**, not newly created | ⚠️ **File arrival won't fire** → use **scheduled** |
| More than **10 tables** to monitor | ⚠️ **Exceeds the table update limit** |
| **External tables** in the path | ⚠️ Not supported by file arrival |

> ⭐ **Check the constraint before the preference.** "Overwritten files don't trigger" and "10-table maximum" are the two most likely to appear as the hidden disqualifier in a scenario.

---

## 🔑 Remember

- ⭐⭐ **Time-based = fires on the clock regardless of data. Data-driven = fires because data arrived.**
- **Time-based = scheduled/cron.** **Data-driven = file arrival + table update.**
- ⭐ Data-driven **waits when data is late**, **runs immediately when early**, and **doesn't run when nothing arrives**
- ⭐ Table update triggers let jobs run "**without knowledge of the processes that update a table**" — decoupling
- ⭐ **"ALL tables" condition** = the pipeline-dependency answer
- ⭐ **"Wait after last change" / debouncing** = batched arrivals
- ⭐ **"Minimum time between triggers" / cooldown** = rate limiting
- ⭐ **Both data-driven triggers are essentially free** — cheaper than over-frequent scheduling
- ⚠️ **Both require Unity Catalog** — no UC means scheduled
- ⚠️ **Overwritten files don't trigger file arrival**; **max 10 tables** per table-update trigger; **no wildcards**
- ⚠️ **Dependencies inside one job = task dependencies, not triggers**; across jobs = **`Run Job`** or a table update trigger

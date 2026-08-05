# 4.3 — Dependencies & the DAG ⭐

> **Objective:** Configure common tasks and **their dependencies** using Lakeflow Jobs and its **DAG-based task graph**.

---

## The task graph

Dependencies form a **Directed Acyclic Graph (DAG)**. Databricks:

> "Runs **upstream tasks before running downstream tasks**, running **as many of them in parallel as possible**."

```
      ingest_a ──┐
                 ├──→ transform ──→ dashboard_refresh
      ingest_b ──┘
```

- `ingest_a` and `ingest_b` run **in parallel** (no dependency between them)
- `transform` waits for **both**
- `dashboard_refresh` waits for `transform`

> ⭐ **Parallelism is automatic.** You don't configure it — you configure *dependencies*, and Databricks parallelizes whatever isn't dependent. Tasks with no dependency on each other **always run concurrently**.

---

## `Run if` dependency conditions ⭐⭐

By default a task runs only when all its upstream dependencies **succeeded**. `Run if` changes that. **Six options** — memorize all six:

| # | `Run if` | Condition | Status if unmet |
|---|---|---|---|
| 1 | ⭐ **All succeeded** *(default)* | "All dependencies have run and succeeded" | **`Upstream failed`** |
| 2 | **At least one succeeded** | "At least one dependency has succeeded" | **`Upstream failed`** |
| 3 | **None failed** | "None of the dependencies failed, **and at least one dependency was run**" | **`Upstream failed`** |
| 4 | ⭐ **All done** | "The task is run after all its dependencies have run, **regardless of the status**" | *(never unmet)* |
| 5 | **At least one failed** | "At least one dependency failed" | **`Excluded`** |
| 6 | **All failed** | "All dependencies have failed" | **`Excluded`** |

### ⭐⭐ The two status outcomes — the key distinction

| Unmet condition | Resulting status | Meaning |
|---|---|---|
| **All succeeded / At least one succeeded / None failed** | **`Upstream failed`** | Treated as a **failure** |
| **At least one failed / All failed** | **`Excluded`** | Treated as **"not applicable"**, not a failure |

> ⭐ This makes sense once you see the intent: conditions 1–3 are **"proceed on success"** paths — if they don't fire, something went wrong. Conditions 5–6 are **error-handling paths** — if they don't fire, that's good news, so the task is merely **excluded**.

### Cascading

> "**Excluded tasks cascade along dependency chains**: if all dependencies are excluded, the dependent task is also excluded."

---

## Common patterns ⭐

### Cleanup / notification that always runs

```
  main_task ──→ cleanup_task     (Run if: ALL DONE)
```
**`All done`** runs the task regardless of upstream success or failure — the standard "always run cleanup/notification" pattern.

### Failure-handling branch

```
  main_task ──→ alert_task       (Run if: AT LEAST ONE FAILED)
```
Fires **only** on failure. When the main task succeeds, `alert_task` is **`Excluded`** — not failed.

### Best-effort continuation

```
  source_a ──┐
  source_b ──┼──→ aggregate      (Run if: AT LEAST ONE SUCCEEDED)
  source_c ──┘
```
Proceeds if any source landed.

### Tolerate skips but not failures

```
  upstream ──→ downstream        (Run if: NONE FAILED)
```
⚠️ Note the extra clause: **"and at least one dependency was run."** If everything upstream was skipped, this is **not** satisfied.

---

## `Run if` vs. `If/else` ⭐

Both create conditional behavior, but they're different mechanisms:

| | **`Run if` condition** | **`If/else` condition task`** |
|---|---|---|
| What it is | ⭐ A **setting on a task's dependencies** | ⭐ A **separate task type** |
| Decides based on | **Status** of upstream tasks (succeeded/failed) | ⭐ A **boolean expression** you write |
| Use for | "Run this only when upstream failed / all done" | "Run path A if row_count > 0, else path B" |

> ⭐ **The distinction to hold onto:** `Run if` reacts to **task outcomes**; `If/else` evaluates **data or parameter values**.

See `04-control-flow.md` for `If/else`.

---

## 🔑 Remember

- Dependencies form a ⭐ **DAG**; upstream runs before downstream, **as many in parallel as possible**
- Tasks with **no mutual dependency run in parallel automatically**
- ⭐⭐ **Six `Run if` options**: **All succeeded (default) · At least one succeeded · None failed · All done · At least one failed · All failed**
- ⭐⭐ Unmet **All succeeded / At least one succeeded / None failed** → **`Upstream failed`**
- ⭐⭐ Unmet **At least one failed / All failed** → **`Excluded`**
- ⭐ **`All done` runs regardless of status** — the always-run cleanup/notification pattern
- **`None failed`** also requires that **at least one dependency actually ran**
- ⭐ **Excluded cascades**: all dependencies excluded → the dependent task is excluded too
- ⭐ **`Run if` reacts to task STATUS; `If/else` evaluates a BOOLEAN EXPRESSION**

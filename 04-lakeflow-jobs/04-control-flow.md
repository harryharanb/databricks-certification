# 4.4 — Control Flow: Branching, Looping & Retries ⭐

> **Objective:** Implement **control flows** (**retries and conditional tasks such as branching and looping**) using Lakeflow Jobs for pipeline orchestration.

The objective names three mechanisms: **retries**, **branching**, **looping**. One section each.

---

## Branching — the `If/else condition` task ⭐

> The If/else condition task "**allow[s] you to add branching logic to your job**" by executing job segments **based on boolean expression results** — for example, running transformations only after successful data ingestion.

### How it works

The task evaluates a **boolean expression**; downstream tasks are attached to the **true** branch or the **false** branch.

```
                    ┌── (true) ──→ full_refresh_task
   check_row_count ─┤
                    └── (false) ─→ incremental_task
```

The condition typically references a **dynamic value** or **task value** — e.g. a row count set by an upstream task, or a job parameter:

```
{{tasks.count_rows.values.row_count}}  >  0
{{job.parameters.environment}}  ==  "prod"
```

> ⭐ **`If/else` vs. `Run if`:** `If/else` evaluates **a boolean expression over data/parameters**; `Run if` reacts to **upstream task status**. See `03-dependencies-dag.md`.

---

## Looping — the `For each` task ⭐⭐

> "Run a **nested task in a loop**, passing a **different set of parameters to each iteration**."

### Structure

Two components:

1. The **`For each` task** — the loop controller
2. A **nested task** — any standard task type ⚠️ **except another `For each` task** (no nesting)

```
For each  (input: ["us", "eu", "apac"])
   └── nested task: notebook   → runs 3 times, once per region
```

### Concurrency ⭐

| | |
|---|---|
| **Default** | ⭐ **Sequential — concurrency = 1** |
| **Parallel** | Set a concurrency value to run iterations simultaneously |

> ⭐ **The default is sequential.** If a scenario says "process each region in parallel," you must **explicitly set concurrency** — it doesn't happen by default.

### Three ways to supply input values ⭐

| Method | Syntax | Limit |
|---|---|---|
| **Direct JSON** | A JSON-formatted array in the UI | ⭐ **5,000 characters** |
| **Task values** | `{{tasks.<task_name>.values.<task_value_name>}}` | ⭐ **48 KB** |
| **Job parameters** | `{{job.parameters.<name>}}` | ⭐ **10,000 characters** |

> ⭐ **Task values allow by far the largest input (48 KB)** — that's the answer when a loop input is computed dynamically and could be large.

### Referencing the current iteration ⭐

| Reference | Returns |
|---|---|
| **`{{input}}`** | The **entire** iteration value |
| **`{{input.<key>}}`** | A **specific property** of the iteration object |

### Limitations ⚠️

- ⭐ **The `For each` task fails if its upstream input source is disabled**
- ⭐ **Downstream tasks cannot depend directly on the nested task** — only on the **parent `For each` task**
- **Cannot nest a `For each` inside a `For each`**

---

## Retries ⭐

### Task-level retry policy

| Setting | Detail |
|---|---|
| **Max retries** | Number of retry attempts after a failure |
| **Retry interval** | ⭐ "Calculated in **milliseconds between the start of the failed run and the subsequent retry run**" |

> ⭐ Note the measurement: **start of the failed run → start of the retry**, not from failure time.

### Special retry behaviors

| Context | Behavior |
|---|---|
| ⭐ **Serverless jobs** | **Auto-optimize retries by default** — ⚠️ **disable retries for non-idempotent jobs** |
| ⭐ **Continuous jobs** | Use **exponential backoff** when consecutive failures exceed a threshold |

### ⚠️ Retries and idempotency

A retry re-runs the task **from the beginning**. If the task partially wrote data before failing, the retry can **duplicate output**.

> ⭐ **Design tasks to be idempotent** — prefer **overwrite or merge** over **append**. This is the same caution the docs give for repair runs (`08-monitoring-repair.md`).

### Retries vs. repair ⭐

| | **Retries** | **Repair** |
|---|---|---|
| Trigger | ⭐ **Automatic** on failure | ⭐ **Manual** intervention |
| Scope | The failing task | **Unsuccessful tasks + their dependents** |
| Purpose | Transient failures (network blips, cluster hiccups) | After **fixing the root cause** |

---

## The schema-evolution retry pattern ⭐

Recall from Domain 2: Auto Loader's default `addNewColumns` mode **intentionally fails the stream** with `UnknownFieldException` when a new column appears, expecting a restart.

> ⭐ **That restart is a job retry.** Configuring a retry policy is what makes Auto Loader schema evolution automatic in production. This is a genuine cross-domain connection — a scenario could present it as either an ingestion question or an orchestration question.

---

## 🔑 Remember

- Three control-flow mechanisms: ⭐ **retries · branching (If/else) · looping (For each)**
- ⭐ **If/else condition task = branching on a BOOLEAN EXPRESSION**
- ⭐ **`Run if` reacts to task status; `If/else` evaluates an expression**
- ⭐⭐ **`For each` runs a nested task in a loop**, one set of parameters per iteration
- ⚠️ **Cannot nest `For each` inside `For each`**
- ⭐ **Default concurrency is 1 (sequential)** — parallelism must be set explicitly
- Input limits: ⭐ **direct JSON 5,000 chars · task values 48 KB · job parameters 10,000 chars**
- Reference the iteration with ⭐ **`{{input}}`** or **`{{input.<key>}}`**
- ⭐ **Downstream tasks depend on the parent `For each`, never on the nested task**
- **Retry interval is measured from the START of the failed run to the retry run**
- ⭐ **Serverless auto-retries — disable for non-idempotent jobs**
- **Continuous jobs use exponential backoff**
- ⭐ **Retries = automatic; repair = manual after fixing the cause**
- ⭐ Make tasks **idempotent** — prefer **overwrite/merge** over **append**

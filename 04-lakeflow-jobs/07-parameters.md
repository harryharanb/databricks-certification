# 4.7 — Parameters & Dynamic Value References

> **Objectives:** configuring tasks · control flow (`If/else` conditions and `For each` inputs depend on these).

---

## Four parameterization concepts ⭐

| Concept | Definition |
|---|---|
| **Job parameters** | "A key-value pair defined at the **job level** and **pushed down to tasks**" |
| **Task parameters** | "A key-value pair or **JSON array** defined at the **task level**" |
| **Dynamic value references** | "A syntax for referencing **job conditions, metadata, and parameters** when configuring tasks" |
| ⭐ **Task values** | "A syntax for **capturing and referencing values generated during task runs**" — how tasks **pass data to each other** |

### Job vs. task parameters

- **Job parameters** are defined once and **distributed to all tasks**
- Users with permission can override defaults via ⭐ **"Run now with different parameters"** or the **REST API**
- **Task parameters** are per-task

### How different task types receive parameters ⭐

| Task type | Mechanism |
|---|---|
| ⭐ **Notebook** | **`dbutils.widgets`** |
| **Python script** | **Command-line arguments** |

---

## Dynamic value references ⭐

**Syntax: double curly braces `{{ }}`.** At run time the placeholder is replaced with the actual value.

> Example: "if your run ID is `550315892394120`, the value for `job_run_id` evaluates to `job_550315892394120`."

⚠️ **Key constraint:** contents are **not evaluated as expressions** — you **cannot perform operations** inside the braces.

### Job-level references

| Reference | Returns |
|---|---|
| `{{job.id}}` | Unique job identifier |
| `{{job.name}}` | Job name at runtime |
| `{{job.run_id}}` | Unique run identifier |
| `{{job.repair_count}}` | Number of repair attempts |
| ⭐ `{{job.parameters.<name>}}` | A job parameter |
| ⭐ `{{job.trigger.type}}` | Trigger type — **periodic, one_time, file_arrival, table, model** |

### Task-level references

| Reference | Returns |
|---|---|
| `{{task.name}}` | Current task's name |
| `{{task.run_id}}` | Current task run ID |
| `{{task.execution_count}}` | ⭐ Execution count **including retries** |
| `{{task.notebook_path}}` | Notebook path (notebook tasks) |
| ⭐ `{{tasks.<task_name>.result_state}}` | Task outcome — **success, failed, canceled, timedout** |
| `{{tasks.<task_name>.error_code}}` | Error details if applicable |
| ⭐ `{{tasks.<task_name>.values.<value_name>}}` | ⭐ **Task values — inter-task communication** |

### Time-based references

`{{job.start_time.<argument>}}` · `{{job.trigger.time.<argument>}}` *(rounded to the nearest minute for cron jobs)*

**Available arguments:** `iso_weekday` · `is_weekday` · `iso_date` · `iso_datetime` · `year` · `month` · `day` · `hour` · `minute` · `second` · `timestamp_ms`

### SQL & trigger-specific references

| Reference | Returns |
|---|---|
| `{{tasks.<task_name>.output.rows}}` | ⭐ SQL task output — **limited to 1,000 rows / 48 KB** |
| `{{tasks.<task_name>.output.first_row}}` | First result row |
| `{{tasks.<task_name>.output.first_row.<column_alias>}}` | A specific column value |
| ⭐ `{{job.trigger.file_arrival.location}}` | The file trigger location |
| ⭐ `{{job.trigger.table_update.updated_tables}}` | The list of updated tables |
| `{{job.trigger.model.updates}}` | Model update details |

### Workspace & backfill references

`{{workspace.id}}` · `{{workspace.url}}` · `{{backfill.iso_date}}` · `{{backfill.day}}` · `{{backfill.month}}` · `{{backfill.year}}`

### Example

```json
{
  "parameters": [
    { "name": "my_job_id", "default": "{{job.id}}" },
    { "name": "run_date",  "default": "{{job.start_time.iso_date}}" }
  ]
}
```

---

## ⚠️ Important constraints ⭐

| Constraint | Detail |
|---|---|
| ⭐ **Where they work** | **Only in job/task configuration fields** — ⚠️ **NOT directly in notebooks or queries** |
| ⭐ **Silent failures** | "**Syntax errors … are silently ignored and treated as literal strings**" |
| **Loud failures** | A **known namespace with an invalid key** (e.g. `{{job.notebook_url}}`) **does** raise an error |
| **SQL output retention** | **7 days maximum** |

> ⭐⭐ **The silent-failure behavior is very testable.** A typo'd reference doesn't error — your task just receives the literal string `{{job.paramters.env}}`. If a scenario describes a parameter arriving as literal text, that's the cause.

---

## Task values — passing data between tasks ⭐

Task values are how one task **hands a computed value to a downstream task**.

**Set** a value in an upstream task:
```python
dbutils.jobs.taskValues.set(key="row_count", value=1234)
```

**Reference** it downstream:
```
{{tasks.count_rows.values.row_count}}
```

Task values power:
- ⭐ **`If/else` condition expressions** (branch on a computed value)
- ⭐ **`For each` input lists** — with the largest limit of the three input methods (**48 KB**)

---

## 🔑 Remember

- Four concepts: ⭐ **job parameters · task parameters · dynamic value references · task values**
- **Job parameters push down to tasks**; overridable via **"Run now with different parameters"** or the **REST API**
- ⭐ **Notebook tasks get parameters through `dbutils.widgets`**; Python scripts via **command-line args**
- ⭐ Dynamic references use ⭐ **`{{ }}`** and are **NOT evaluated as expressions**
- ⭐ **`{{job.trigger.type}}`** returns **periodic / one_time / file_arrival / table / model**
- ⭐ **`{{tasks.<name>.values.<key>}}`** = task values, the inter-task channel
- **`{{tasks.<name>.result_state}}`** = success / failed / canceled / timedout
- `{{task.execution_count}}` **includes retries**
- ⭐ **`{{job.trigger.table_update.updated_tables}}`** and **`{{job.trigger.file_arrival.location}}`** expose what triggered the run
- ⚠️ ⭐ **References work only in job/task config fields — not inside notebooks or queries**
- ⚠️ ⭐⭐ **Syntax errors are SILENTLY treated as literal strings**
- SQL task output: **1,000 rows / 48 KB**, retained **7 days**
- Set task values with **`dbutils.jobs.taskValues.set()`**

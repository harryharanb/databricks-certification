# Domain 4 — Self-Check

**16% of the exam.** Answer without looking. Miss more than three → reread `CHEATSHEET.md`.

---

## Concepts & compute

1. Name the three orchestration concepts in Lakeflow Jobs.
2. What is the default max concurrent runs, and what happens to runs that exceed it?
3. How long are job runs queued by default, and for which jobs is queueing enabled?
4. What are the three compute options for a job, and which is wrong for scheduled production work?
5. What two things does serverless jobs compute require?
6. Which task types are supported on serverless jobs?
7. ⭐ What does serverless do about retries by default, and when should you change it?

## Task types

8. Which four task types does the exam objective name explicitly?
9. Which three task types implement control flow?
10. What does the `Run Job` task do, and why would you use it?
11. How does a notebook task receive parameters? A Python script task?
12. What status does a task get when it exceeds its timeout?
13. Can notifications be set per task, or only per job?

## Dependencies & the DAG

14. How does Databricks decide what runs in parallel?
15. ⭐ Name all six `Run if` conditions.
16. ⭐ Which `Run if` conditions produce `Upstream failed` when unmet, and which produce `Excluded`?
17. What's the extra requirement hidden in the "None failed" condition?
18. Which `Run if` condition would you use for a cleanup task that must always run?
19. Which would you use for an alert task that fires only on failure — and what status does it get when the job succeeds?
20. What happens to a task whose dependencies were all excluded?
21. ⭐ What's the difference between a `Run if` condition and an `If/else` condition task?

## Control flow

22. What does the `For each` task do, and what are its two components?
23. ⭐ What's the default concurrency of a `For each` task?
24. Name the three ways to supply input values to `For each` and their size limits.
25. How do you reference the current iteration's value? A specific property of it?
26. Can a downstream task depend directly on the nested task inside a `For each`?
27. Can you nest a `For each` inside another `For each`?
28. How is the retry interval measured?
29. What retry behavior do continuous jobs use?
30. ⭐ Why must tasks be idempotent, and which write modes should you prefer?

## Triggers

31. ⭐ Name all six trigger types.
32. Which three are named in the exam objective?
33. ⭐ How often does a file arrival trigger check for new files?
34. What are the requirements for a file arrival trigger (UC, location type, permissions)?
35. ⭐ Does overwriting an existing file fire a file arrival trigger?
36. What two path restrictions apply to file arrival triggers?
37. What are the limits without file events enabled?
38. ⭐ What's the difference between cooldown and debouncing?
39. ⭐ What's the maximum number of tables per table update trigger?
40. What privilege do you need on tables monitored by a table update trigger?
41. Which table types can a table update trigger monitor?
42. ⭐ When monitoring several tables, what two firing conditions can you choose?
43. What does "wait after last change" solve?
44. Do file arrival or table update triggers cost extra?

## Choosing triggers

45. ⭐ In one sentence, what's the difference between time-based and data-driven triggers?
46. Data arrives late. What does a scheduled trigger do? A data-driven one?
47. ⭐ A job must run only after all five upstream tables are refreshed. What's the answer?
48. Task B must follow task A in the same job. Which mechanism?
49. Another *job* must finish first. Which two options?
50. ⭐ Name three constraints that would force you back to a scheduled trigger.

## Parameters, monitoring & repair

51. What are the four parameterization concepts?
52. ⭐ What happens if you typo a dynamic value reference?
53. Where can dynamic value references be used — and where can't they?
54. ⭐ How does one task pass a computed value to another?
55. What does `{{job.trigger.type}}` return?
56. ⭐ Which run view shows dependencies and upstream blockers? Which shows slow tasks? Which shows historical per-task status?
57. ⭐ How does Databricks determine whether a job run succeeded?
58. What does "Succeeded with failures" mean?
59. How long is run history retained, and what's the runs-list filter window?
60. ⭐ What does a repair run rerun, and what does it not rerun?
61. What are three limitations of repair runs?

---

<details>
<summary><strong>Answers</strong></summary>

1. **Job** (orchestration unit), **task** (unit of work), **trigger** (what starts the run).
2. **1.** Runs exceeding max concurrency are **skipped** (or queued, if queueing is on).
3. Up to **48 hours**; queueing is **enabled by default for UI-created jobs**.
4. **Jobs compute, serverless, all-purpose.** ⚠️ **All-purpose** is wrong for scheduled production work — expensive.
5. **Unity Catalog enabled** and workloads supporting **standard access mode**.
6. **Notebook, Python script, dbt, Python wheel, and JAR** (JAR in public preview).
7. ⭐ It **auto-retries failed tasks by default**. **Disable retries for non-idempotent jobs**, since a retry could duplicate output.
8. **Notebook, SQL (query), dashboard, and pipeline.**
9. **Run Job, If/else condition, For each.**
10. Calls **another job** as a task — enables modular, reusable job composition and parent/child hierarchies.
11. Notebook → **`dbutils.widgets`**. Python script → **command-line arguments**.
12. **`Timed Out`**
13. ⭐ **Both** — notifications can be set at the task level or the job level.
14. Dependencies form a **DAG**; Databricks runs upstream before downstream and runs **as many tasks in parallel as possible**. Tasks with no mutual dependency run concurrently automatically.
15. **All succeeded** (default) · **At least one succeeded** · **None failed** · **All done** · **At least one failed** · **All failed.**
16. ⭐ **`Upstream failed`**: All succeeded, At least one succeeded, None failed. **`Excluded`**: At least one failed, All failed. (**All done** is never unmet.)
17. "**And at least one dependency was run**" — if everything upstream was skipped, the condition isn't satisfied.
18. ⭐ **All done** — it runs regardless of upstream status.
19. **At least one failed.** When the job succeeds, the alert task is **`Excluded`** (not failed).
20. ⭐ It is also **excluded** — exclusion **cascades** along dependency chains.
21. ⭐ **`Run if` is a setting on a task's dependencies that reacts to upstream task STATUS.** **`If/else` is a separate task type that evaluates a BOOLEAN EXPRESSION** over data/parameters.
22. Runs a **nested task in a loop**, passing different parameters per iteration. Components: the **`For each` task** (controller) and a **nested task**.
23. ⭐ **1 — sequential.** Parallelism must be configured explicitly.
24. **Direct JSON** (5,000 characters) · **Task values** (48 KB) · **Job parameters** (10,000 characters).
25. **`{{input}}`** for the whole value; **`{{input.<key>}}`** for a property.
26. ⭐ **No** — downstream tasks can only depend on the **parent `For each` task**.
27. ⭐ **No** — the nested task can be any task type **except another `For each`**.
28. In **milliseconds from the start of the failed run to the start of the retry run**.
29. **Exponential backoff**, when consecutive failures exceed a threshold.
30. ⭐ Retries and repairs **rerun the task from the beginning**, so a partially-completed task can **duplicate output**. Prefer **overwrite or merge** over **append**.
31. **Scheduled (cron), table update, file arrival, model update (Beta), continuous, manual (none).**
32. **Scheduled, file arrival, and table update.**
33. ⭐ **Best effort every minute.**
34. **Unity Catalog enabled**; a **UC volume or external location**; **`READ`** on the storage location and **`CAN MANAGE`** on the job. File events enabled is recommended.
35. ⭐ **No** — only **new files** trigger runs.
36. **No wildcards** and **no external tables** in the path.
37. Max **50 jobs per workspace** with triggers on such locations, and storage limited to **10,000 files**.
38. ⭐ **Cooldown** limits the job to **at most one run per interval**. **Debouncing** waits a set time **after the most recent file arrives**, with **each new arrival resetting the timer**.
39. ⭐ **10.**
40. **`SELECT`** on the monitored objects.
41. **UC Delta and Iceberg managed tables, UC external tables backed by Delta Lake, materialized views, streaming tables, UC views and metric views** (plus OpenSharing objects and system tables in Beta).
42. ⭐ Fire when **any** table updates, or when **all** monitored tables update.
43. **Batched arrivals** — it waits until updates stop before running, so the whole batch is processed in one run.
44. **No** — only cloud provider costs for listing files/tables and reading storage updates.
45. ⭐ **A time-based trigger fires on the clock whether or not the data is ready; a data-driven trigger fires because the data arrived.**
46. Scheduled: **runs anyway**, on stale or missing data. Data-driven: **waits** and runs when the data actually lands.
47. ⭐ **Table update trigger with the "all tables" condition.**
48. **Task dependencies in the DAG** — not a trigger.
49. A **`Run Job` task**, or a **table update trigger** on the other job's output tables.
50. Any three: **no Unity Catalog**; **path needs wildcards**; **source files are overwritten rather than newly created**; **more than 10 tables to monitor**; **external tables in the path**.
51. **Job parameters, task parameters, dynamic value references, task values.**
52. ⭐ **Nothing visible** — "syntax errors are **silently ignored and treated as literal strings**." The task receives the literal `{{...}}` text. (A known namespace with an invalid key *does* error.)
53. **Only in job/task configuration fields.** ⚠️ **Not directly inside notebooks or queries.**
54. ⭐ **Task values** — set with **`dbutils.jobs.taskValues.set()`**, read via **`{{tasks.<task_name>.values.<key>}}`**.
55. The trigger type: **periodic, one_time, file_arrival, table, model**.
56. ⭐ **Graph view** = dependencies/upstream blockers. **Timeline view** = slow tasks, dependencies and overlap. **Matrix view** = historical per-task status, color-coded green/red.
57. ⭐ Based on the outcome of the job's **leaf tasks** — those with **no downstream dependencies**.
58. Some tasks failed, but the **leaf tasks succeeded**, so the run is reported as successful overall.
59. Retained **60 days**; the runs list filters within the last **48 hours**.
60. ⭐ Reruns **all unsuccessful (failed or canceled) tasks and any tasks dependent on them**. **Successful tasks are not rerun.**
61. Any three: requires **2+ tasks** (single-task jobs use Run now); **creates a new job cluster** when tasks share job clusters; **reruns tasks from the beginning**, so non-idempotent tasks may duplicate output; duration spans from the original run start through the final repair.

</details>

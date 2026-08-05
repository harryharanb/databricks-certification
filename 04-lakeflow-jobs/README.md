# Domain 4 — Working with Lakeflow Jobs

**Weight: 16% · ~7 of 45 questions**

> ⚠️ **Lakeflow Jobs was formerly called Databricks Workflows.** This is one of the three new sections added in the May 2026 exam revision — pre-2026 study material won't cover it as its own domain.

## Official objectives

1. Implement **control flows** (**retries and conditional tasks such as branching and looping**) using Lakeflow Jobs for pipeline orchestration.
2. Configure **common tasks** (**notebook, SQL query, dashboard, and pipeline tasks**) and their **dependencies** using Lakeflow Jobs and its **DAG-based task graph**.
3. Implement **job schedules** with an understanding of **trigger types** (**scheduled, file arrival, and table update**).
4. **Choose between time-based and data-driven triggers** based on data availability and pipeline dependencies.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Jobs concepts & compute | [`01-jobs-concepts.md`](01-jobs-concepts.md) | 1, 2 |
| 2 | Task types | [`02-task-types.md`](02-task-types.md) | 2 |
| 3 | Dependencies & the DAG ⭐ | [`03-dependencies-dag.md`](03-dependencies-dag.md) | 2 |
| 4 | Control flow: branching, looping, retries ⭐ | [`04-control-flow.md`](04-control-flow.md) | 1 |
| 5 | Triggers & schedules ⭐ | [`05-triggers-schedules.md`](05-triggers-schedules.md) | 3 |
| 6 | **Choosing a trigger** ⭐⭐ | [`06-choosing-triggers.md`](06-choosing-triggers.md) | 4 |
| 7 | Parameters & dynamic values | [`07-parameters.md`](07-parameters.md) | 1, 2 |
| 8 | Monitoring & repair | [`08-monitoring-repair.md`](08-monitoring-repair.md) | 1 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## Where the questions concentrate

Objectives 3 and 4 are **both about triggers** — that's half the domain's wording spent on one topic. Objective 4 in particular ("choose between time-based and data-driven triggers") is explicitly a decision objective.

Priority order:

1. **Triggers** (files 05, 06) — two of four objectives
2. **Run-if conditions and control flow** (files 03, 04) — the six `Run if` options are precisely enumerable and therefore very testable
3. **Task types** (file 02) — the objective names four specifically: **notebook, SQL query, dashboard, pipeline**

## Suggested study order

1. **Foundations:** 01 → 02 → 03
2. **Control flow:** 04
3. **The heart of the domain:** 05 → 06
4. **Supporting detail:** 07 → 08
5. `CHEATSHEET.md`, then `SELF-CHECK.md`

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [Lakeflow Jobs](https://docs.databricks.com/aws/en/jobs/) · [Configure tasks](https://docs.databricks.com/aws/en/jobs/configure-task) · [Job settings](https://docs.databricks.com/aws/en/jobs/settings)
- [Triggers & schedules](https://docs.databricks.com/aws/en/jobs/triggers) · [File arrival triggers](https://docs.databricks.com/aws/en/jobs/file-arrival-triggers) · [Table update triggers](https://docs.databricks.com/aws/en/jobs/trigger-table-update)
- [Conditional tasks & Run if](https://docs.databricks.com/aws/en/jobs/conditional-tasks) · [For each task](https://docs.databricks.com/aws/en/jobs/for-each)
- [Parameters](https://docs.databricks.com/aws/en/jobs/parameters) · [Dynamic value references](https://docs.databricks.com/aws/en/jobs/dynamic-value-references)
- [Monitor jobs](https://docs.databricks.com/aws/en/jobs/monitor) · [Repair job failures](https://docs.databricks.com/aws/en/jobs/repair-job-failures) · [Serverless jobs](https://docs.databricks.com/aws/en/jobs/run-serverless-jobs)

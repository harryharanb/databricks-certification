# §1 — Developing Code for Data Processing using Python and SQL

> ⭐⭐ **The largest new section — 8 new objectives.** Also the one that most clearly separates Professional from Associate: it's about writing code that is **modular, tested and production-grade**, not just code that runs.

## Official objectives

**Using Python and Tools for development**
1. ⭐ "Design and implement a scalable Python project structure optimized for Declarative Automation Bundles (DABs), enabling modular development, deployment automation, and CI/CD integration."
2. ⭐ "Manage and troubleshoot external third-party library installations and dependencies in Databricks, including PyPI packages, local wheels, and source archives."
3. ⭐ "Develop User-Defined Functions (UDFs) using Pandas/Python UDF."

**Building and Testing an ETL pipeline**
4. 🔗 "Build and manage reliable, production-ready data pipelines for batch and streaming data using Lakeflow Spark Declarative Pipelines and Autoloader."
5. 🔗 "Create and Automate ETL workloads using Jobs via UI/APIs/CLI."
6. 🔗 "Explain the advantages and disadvantages of streaming tables compared to materialized views."
7. ⭐⭐ "Use AUTO CDC APIs (formerly APPLY CHANGES) to simplify CDC in Lakeflow Spark Declarative Pipelines."
8. ⭐ "Compare Spark Structured Streaming and Lakeflow Spark Declarative Pipelines to determine the optimal approach for building scalable ETL pipelines."
9. 🔗 "Create a pipeline component that uses control flow operators (e.g., if/else, for/each, etc.)."
10. ⭐ "Choose the appropriate configs for environments and dependencies, high memory for notebook tasks, and auto-optimization to disallow retries."
11. ⭐⭐ "Develop unit and integration tests using assertDataFrameEqual, assertSchemaEqual, DataFrame.transform, and testing frameworks, to ensure code correctness, including a built-in debugger."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Python project structure for bundles | [`01-python-project-structure.md`](01-python-project-structure.md) |
| 2 | Libraries and dependencies | [`02-libraries-dependencies.md`](02-libraries-dependencies.md) |
| 3 | UDFs — Python and Pandas | [`03-udfs.md`](03-udfs.md) |
| 4 | **AUTO CDC** ⭐⭐ | [`04-auto-cdc.md`](04-auto-cdc.md) |
| 5 | Structured Streaming vs. pipelines ⭐ | [`05-streaming-vs-sdp.md`](05-streaming-vs-sdp.md) |
| 6 | Compute configs | [`06-compute-configs.md`](06-compute-configs.md) |
| 7 | **Testing and debugging** ⭐⭐ | [`07-testing.md`](07-testing.md) |

## 🔗 Already covered in the Associate

| Objective | Where |
|---|---|
| Auto Loader + pipelines for batch and streaming | [`../../de-associate/02-ingestion/02-auto-loader.md`](../../de-associate/02-ingestion/02-auto-loader.md) |
| Jobs via UI (API/CLI → [`../05-monitoring-alerting/03-rest-api-cli.md`](../05-monitoring-alerting/03-rest-api-cli.md)) | [`../../de-associate/04-lakeflow-jobs/`](../../de-associate/04-lakeflow-jobs/) |
| Streaming tables vs. materialized views | [`../../de-associate/03-transformation/07-gold-layer-objects.md`](../../de-associate/03-transformation/07-gold-layer-objects.md) |
| Control flow operators (`if/else`, `for each`) | [`../../de-associate/04-lakeflow-jobs/04-control-flow.md`](../../de-associate/04-lakeflow-jobs/04-control-flow.md) |

## The theme

Three of these topics — project structure, `DataFrame.transform`, and testing — are **one idea seen from different angles**: put logic in importable functions so it can be tested in isolation. A notebook full of cells can only be tested end-to-end, in a workspace, slowly. That's the difference the word "production-grade" is doing in the audience description.

## Sample questions landing here

| Q | Topic | The point |
|---|---|---|
| **2** | [`05-streaming-vs-sdp.md`](05-streaming-vs-sdp.md) | ⭐⭐ Two options give the **same action** with different reasoning — only one is right. Micro-batches are **sequential** |
| **5** | [`06-compute-configs.md`](06-compute-configs.md) | Jobs compute over an interactive cluster for scheduled work |
| **6** | → [`../07-security-compliance/04-secrets-notebooks.md`](../07-security-compliance/04-secrets-notebooks.md) | Secrets are **redacted** when printed |

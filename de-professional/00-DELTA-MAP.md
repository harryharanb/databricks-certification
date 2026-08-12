# Delta Map — every Professional objective, placed

**The coverage checklist.** Every objective from the July 3, 2026 exam guide, quoted verbatim, marked either **⭐ NEW** (written here) or **🔗 COVERED** (already in your Associate notes, with the link).

Use it two ways:
- **Before studying** — skip everything marked 🔗 that you already know cold
- **Before the exam** — confirm nothing was dropped

**Tally: 38 objectives — 27 new, 11 already covered.**

---

## §1 — Developing Code for Data Processing using Python and SQL

### Using Python and Tools for development

| Objective (verbatim) | Status |
|---|---|
| "Design and implement a scalable Python project structure optimized for Declarative Automation Bundles (DABs), enabling modular development, deployment automation, and CI/CD integration." | ⭐ [`01-python-and-testing/01-python-project-structure.md`](01-python-and-testing/01-python-project-structure.md) |
| "Manage and troubleshoot external third-party library installations and dependencies in Databricks, including PyPI packages, local wheels, and source archives." | ⭐ [`01-python-and-testing/02-libraries-dependencies.md`](01-python-and-testing/02-libraries-dependencies.md) |
| "Develop User-Defined Functions (UDFs) using Pandas/Python UDF." | ⭐ [`01-python-and-testing/03-udfs.md`](01-python-and-testing/03-udfs.md) |

### Building and Testing an ETL pipeline

| Objective (verbatim) | Status |
|---|---|
| "Build and manage reliable, production-ready data pipelines for batch and streaming data using Lakeflow Spark Declarative Pipelines and Autoloader." | 🔗 Auto Loader → [`../de-associate/02-ingestion/02-auto-loader.md`](../de-associate/02-ingestion/02-auto-loader.md) · pipelines → [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md) |
| "Create and Automate ETL workloads using Jobs via UI/APIs/CLI." | 🔗 [`../de-associate/04-lakeflow-jobs/`](../de-associate/04-lakeflow-jobs/) · ⭐ API/CLI → [`05-monitoring-alerting/03-rest-api-cli.md`](05-monitoring-alerting/03-rest-api-cli.md) |
| "Explain the advantages and disadvantages of streaming tables compared to materialized views." | 🔗 [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md) |
| "Use AUTO CDC APIs (formerly APPLY CHANGES) to simplify CDC in Lakeflow Spark Declarative Pipelines." | ⭐⭐ [`01-python-and-testing/04-auto-cdc.md`](01-python-and-testing/04-auto-cdc.md) |
| "Compare Spark Structured Streaming and Lakeflow Spark Declarative Pipelines to determine the optimal approach for building scalable ETL pipelines." | ⭐ [`01-python-and-testing/05-streaming-vs-sdp.md`](01-python-and-testing/05-streaming-vs-sdp.md) |
| "Create a pipeline component that uses control flow operators (e.g., if/else, for/each, etc.)." | 🔗 job-level → [`../de-associate/04-lakeflow-jobs/04-control-flow.md`](../de-associate/04-lakeflow-jobs/04-control-flow.md) |
| "Choose the appropriate configs for environments and dependencies, high memory for notebook tasks, and auto-optimization to disallow retries." | ⭐ [`01-python-and-testing/06-compute-configs.md`](01-python-and-testing/06-compute-configs.md) |
| "Develop unit and integration tests using assertDataFrameEqual, assertSchemaEqual, DataFrame.transform, and testing frameworks, to ensure code correctness, including a built-in debugger." | ⭐⭐ [`01-python-and-testing/07-testing.md`](01-python-and-testing/07-testing.md) |

---

## §2 — Data Ingestion & Acquisition

| Objective (verbatim) | Status |
|---|---|
| "Design and implement data ingestion pipelines to efficiently ingest a variety of data formats including Delta Lake, Parquet, ORC, AVRO, JSON, CSV, XML, Text and Binary from diverse sources such as message buses and cloud storage." | 🔗 [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) — formats, Auto Loader, Kafka/Kinesis/Pub-Sub all unchanged |
| "Create an append-only data pipeline capable of handling both batch and streaming data using Delta." | ⭐ [`02-ingestion/01-append-only-pipelines.md`](02-ingestion/01-append-only-pipelines.md) |

> **§2 is the lightest section.** Almost everything is Associate material. Skim, confirm, move on.

---

## §3 — Data Transformation, Cleansing, and Quality

| Objective (verbatim) | Status |
|---|---|
| "Write efficient Spark SQL and PySpark code to apply advanced data transformations, including window functions, joins, and aggregations, to manipulate and analyze large Datasets." | ⭐ window functions → [`03-transformation/01-window-functions.md`](03-transformation/01-window-functions.md) · 🔗 joins/aggs → [`../de-associate/03-transformation/03-joins-unions.md`](../de-associate/03-transformation/03-joins-unions.md), [`../de-associate/03-transformation/05-dedup-aggregation.md`](../de-associate/03-transformation/05-dedup-aggregation.md) |
| "Develop a quarantining process for bad data with Lakeflow Spark Declarative Pipelines, or autoloader in classic jobs." | ⭐ [`03-transformation/02-quarantine.md`](03-transformation/02-quarantine.md) |

---

## §4 — Data Sharing and Federation ⭐⭐ ENTIRELY NEW

| Objective (verbatim) | Status |
|---|---|
| "Demonstrate delta sharing securely between Databricks deployments using Databricks to Databricks Sharing (D2D) or to external platforms using the open sharing protocol (D2O)." | ⭐⭐ [`04-sharing-federation/01-delta-sharing.md`](04-sharing-federation/01-delta-sharing.md) · [`04-sharing-federation/02-d2d-vs-d2o.md`](04-sharing-federation/02-d2d-vs-d2o.md) |
| "Configure Lakehouse Federation with proper governance across the supported source Systems." | ⭐⭐ [`04-sharing-federation/03-lakehouse-federation.md`](04-sharing-federation/03-lakehouse-federation.md) |
| "Use Delta Share to share live data from Lakehouse to any computing platform." | ⭐⭐ [`04-sharing-federation/02-d2d-vs-d2o.md`](04-sharing-federation/02-d2d-vs-d2o.md) |

> ⚠️ **These were removed from the Associate exam in May 2026.** Your Associate notes say to skip them — that guidance applies to *that* exam only.

---

## §5 — Monitoring and Alerting

| Objective (verbatim) | Status |
|---|---|
| "Use system tables for observability over resource utilization, cost, auditing and workload monitoring." | ⭐⭐ [`05-monitoring-alerting/01-system-tables.md`](05-monitoring-alerting/01-system-tables.md) |
| "Use Query Profiler UI and Spark UI to monitor workloads." | 🔗 [`../de-associate/06-troubleshooting/02-spark-ui.md`](../de-associate/06-troubleshooting/02-spark-ui.md) |
| "Use the Databricks REST APIs/Databricks CLI for monitoring jobs and pipelines." | ⭐ [`05-monitoring-alerting/03-rest-api-cli.md`](05-monitoring-alerting/03-rest-api-cli.md) |
| "Use Lakeflow Spark Declarative Pipelines Event Logs to monitor pipelines." | ⭐⭐ [`05-monitoring-alerting/02-pipeline-event-logs.md`](05-monitoring-alerting/02-pipeline-event-logs.md) |
| "Use SQL Alerts to monitor data quality." | ⭐ [`05-monitoring-alerting/04-sql-alerts.md`](05-monitoring-alerting/04-sql-alerts.md) |
| "Use the Lakeflow Jobs UI and Jobs API to set up notifications for job status and performance issues." | 🔗 [`../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../de-associate/04-lakeflow-jobs/08-monitoring-repair.md) |

---

## §6 — Cost & Performance Optimization

| Objective (verbatim) | Status |
|---|---|
| "Understand how / why using Unity Catalog managed tables reduces operations Overhead and maintenance burden." | 🔗 [`../de-associate/07-governance/01-managed-vs-external.md`](../de-associate/07-governance/01-managed-vs-external.md) + [`../de-associate/06-troubleshooting/05-predictive-optimization.md`](../de-associate/06-troubleshooting/05-predictive-optimization.md) |
| "Understand delta optimization techniques, such as deletion vectors and liquid clustering." | ⭐ deletion vectors → [`06-cost-performance/01-deletion-vectors.md`](06-cost-performance/01-deletion-vectors.md) · 🔗 liquid clustering → [`../de-associate/06-troubleshooting/04-liquid-clustering.md`](../de-associate/06-troubleshooting/04-liquid-clustering.md) |
| "Understand the optimization techniques used by Databricks to ensure the performance of queries on large datasets (data skipping, file pruning, etc.)." | ⭐ [`06-cost-performance/02-data-skipping.md`](06-cost-performance/02-data-skipping.md) |
| "Apply Change Data Feed (CDF) to address specific limitations of streaming tables and enhance latency." | ⭐⭐ [`06-cost-performance/03-change-data-feed.md`](06-cost-performance/03-change-data-feed.md) |
| "Use the query profile to analyze the query and identify bottlenecks, such as bad data skipping, inefficient types of joins, and data shuffling." | 🔗 [`../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../de-associate/06-troubleshooting/03-skew-shuffle-spill.md) · ⭐ query profile → [`06-cost-performance/04-query-profile.md`](06-cost-performance/04-query-profile.md) |

---

## §7 — Ensuring Data Security and Compliance

| Objective (verbatim) | Status |
|---|---|
| "Use ACLs to secure Workspace Objects, enforcing the principle of least privilege, including enforcing principles like least privilege, policy enforcement." | 🔗 [`../de-associate/07-governance/`](../de-associate/07-governance/) + [`../deep-dives/02-auth-and-access.md`](../deep-dives/02-auth-and-access.md) |
| "Use row filters and column masks to filter and mask sensitive table data." | 🔗 [`../de-associate/07-governance/06-row-column-security.md`](../de-associate/07-governance/06-row-column-security.md) |
| "Apply anonymization and pseudonymization methods, such as Hashing, Tokenization, Suppression, and generalization, to confidential data." | ⭐⭐ [`07-security-compliance/01-anonymization.md`](07-security-compliance/01-anonymization.md) |
| "Implement a compliant batch & streaming pipeline that detects and applies masking of PII to ensure data privacy." | ⭐ [`07-security-compliance/02-pii-pipelines.md`](07-security-compliance/02-pii-pipelines.md) |
| "Develop a data purging solution ensuring compliance with data retention policies." | ⭐⭐ [`07-security-compliance/03-purging-retention.md`](07-security-compliance/03-purging-retention.md) |

---

## §8 — Data Governance

| Objective (verbatim) | Status |
|---|---|
| "Create and add descriptions/metadata about enterprise data to make it more discoverable." | ⭐ [`08-governance/01-metadata-discoverability.md`](08-governance/01-metadata-discoverability.md) |
| "Demonstrate understanding of Unity Catalog permission inheritance model." | 🔗 [`../de-associate/07-governance/03-security-hierarchy.md`](../de-associate/07-governance/03-security-hierarchy.md) |

> **§8 is the second-lightest section.** One new topic; the inheritance model is unchanged from the Associate.

---

## §9 — Debugging and Deploying

| Objective (verbatim) | Status |
|---|---|
| "Identify pertinent diagnostic information using Spark UI, cluster logs, system tables, and query profiles to troubleshoot errors." | 🔗 [`../de-associate/06-troubleshooting/`](../de-associate/06-troubleshooting/) · ⭐ system tables → [`05-monitoring-alerting/01-system-tables.md`](05-monitoring-alerting/01-system-tables.md) |
| "Analyze the errors and remediate the failed job runs with job repairs and parameter overrides." | 🔗 repairs → [`../de-associate/04-lakeflow-jobs/08-monitoring-repair.md`](../de-associate/04-lakeflow-jobs/08-monitoring-repair.md) · ⭐ parameter overrides → [`09-debugging-deploying/01-repairs-overrides.md`](09-debugging-deploying/01-repairs-overrides.md) |
| "Use Lakeflow Spark Declarative Pipelines event logs and the Spark UI to debug Lakeflow Spark Declarative Pipelines and Spark pipelines." | ⭐ [`05-monitoring-alerting/02-pipeline-event-logs.md`](05-monitoring-alerting/02-pipeline-event-logs.md) |
| "Build and deploy Databricks resources using Declarative Automation Bundles (formerly Databricks Asset Bundles)" | 🔗 [`../de-associate/05-cicd/`](../de-associate/05-cicd/) |
| "Configure and integrate with Git-based CI/CD workflows Databricks Git folders (formerly Repos) for notebook and code deployment." | 🔗 [`../de-associate/05-cicd/01-git-folders.md`](../de-associate/05-cicd/01-git-folders.md) |

---

## §10 — Data Modeling ⭐⭐ ENTIRELY NEW

| Objective (verbatim) | Status |
|---|---|
| "Design and implement scalable data models using Delta Lake to manage large datasets." | ⭐⭐ [`10-data-modeling/01-scalable-delta-models.md`](10-data-modeling/01-scalable-delta-models.md) |
| "Simplify data layout decisions and optimize query performance using Liquid Clustering." | 🔗 [`../de-associate/06-troubleshooting/04-liquid-clustering.md`](../de-associate/06-troubleshooting/04-liquid-clustering.md) |
| "Identify the benefits of using liquid Clustering over Partitioning and ZOrder." | ⭐ [`10-data-modeling/02-clustering-vs-partitioning.md`](10-data-modeling/02-clustering-vs-partitioning.md) |
| "Design Dimensional Models for analytical workloads, ensuring efficient querying and aggregation." | ⭐⭐ [`10-data-modeling/03-dimensional-modeling.md`](10-data-modeling/03-dimensional-modeling.md) |

---

## Objectives that appear ONLY in the sample questions

⚠️ The section outline omits several objectives that the official sample questions explicitly test. **The outline is not the complete syllabus.**

| Objective (from the sample question header) | Q | Status |
|---|---|---|
| "Understand Delta Lake's catalog-metastore operations and ACID compliance behavior" | 1 | ⭐ [`10-data-modeling/04-catalog-metastore-ops.md`](10-data-modeling/04-catalog-metastore-ops.md) |
| "Understand Spark Structured Streaming behaviour and determine the optimal approach for production SLA-ready pipelines" | 2 | ⭐ [`01-python-and-testing/05-streaming-vs-sdp.md`](01-python-and-testing/05-streaming-vs-sdp.md) |
| "Understand the Notebook development environment, variable management and creating secure, configurable code" | 6 | ⭐ [`07-security-compliance/04-secrets-notebooks.md`](07-security-compliance/04-secrets-notebooks.md) |
| "Apply Delta Lake clone to learn how shallow and deep clones interact with source/target tables" | 8 | ⭐⭐ [`10-data-modeling/05-clone.md`](10-data-modeling/05-clone.md) |
| "Create a multi-task job with multiple dependencies" | 9 | 🔗 [`../de-associate/04-lakeflow-jobs/03-dependencies-dag.md`](../de-associate/04-lakeflow-jobs/03-dependencies-dag.md) |

---

## Summary

| | Count |
|---|---|
| ⭐ **New — written here** | **27** |
| 🔗 **Covered — read in `de-associate/`** | **11** |
| **Total objectives** | **38** |

Sections by weight of new material:

```
§1  Python & testing      ████████  8 new
§7  Security/compliance   ████      4 new
§5  Monitoring/alerting   ████      4 new
§10 Data modeling         ████      4 new
§6  Cost/performance      ████      4 new
§4  Sharing/federation    ███       3 new  ⭐⭐ but ALL new
§3  Transformation        ██        2 new
§2  Ingestion             █         1 new
§8  Governance            █         1 new
§9  Debugging/deploying   █         1 new
```

⚠️ Volume isn't the same as difficulty. **§4 has only 3 objectives but is 100% unfamiliar**, whereas §1's 8 objectives sit on Python you probably already write.

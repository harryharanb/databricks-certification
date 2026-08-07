# Databricks Certified Data Engineer Associate — Study Plan

Preparation repo for the **Databricks Certified Data Engineer Associate** exam.
Based on the official exam guide, **exam version as of May 4, 2026** ([PDF](https://www.databricks.com/sites/default/files/2026-05/databricks-certified-data-engineer-associate-exam-guide-may-2026-000.pdf) · [exam page](https://www.databricks.com/learn/certification/data-engineer-associate)).

> ⚠️ The May 2026 version is a major overhaul: 5 sections → 7. Governance dropped from ~1/3 of the exam to 15%; Delta Sharing and Lakehouse Federation were removed; new dedicated sections for **Lakeflow Jobs**, **CI/CD**, and **Troubleshooting/Monitoring/Optimization**. Terminology changed too: Databricks Asset Bundles → **Declarative Automation Bundles**, Repos → **Git Folders**, Delta Live Tables → **Lakeflow Spark Declarative Pipelines**. Ignore study material written before May 2026.

---

## Exam at a glance

| Item | Detail |
|---|---|
| Scored questions | 45 multiple-choice (plus unscored items, extra time factored in) |
| Time limit | 90 minutes (~2 min/question) |
| Registration fee | USD 200 + local taxes |
| Delivery | Online proctored or test center |
| Test aides | None allowed |
| Prerequisites | None required; ~6 months hands-on Databricks experience recommended |
| Languages | English, Japanese, Portuguese (BR), Korean |
| Validity | 2 years (recertify by taking the current live exam) |

**Audience:** ability to use the Databricks Data Intelligence Platform for foundational data engineering — the platform/workspace/architecture, ingestion and loading, transformation and modeling (ETL with PySpark), Lakeflow Jobs, CI/CD, troubleshooting/monitoring/optimization, and governance/security.

---

## Domain weightings

| # | Domain | Weight | ≈ Questions | Deep dive |
|---|---|---|---|---|
| 1 | Databricks Intelligence Platform | 6% | ~3 | `01-platform/` |
| 2 | Data Ingestion and Loading | 21% | ~9 | `02-ingestion/` |
| 3 | Data Transformation and Modeling | 22% | ~10 | `03-transformation/` |
| 4 | Working with Lakeflow Jobs | 16% | ~7 | `04-lakeflow-jobs/` |
| 5 | Implementing CI/CD | 10% | ~5 | `05-cicd/` |
| 6 | Troubleshooting, Monitoring, and Optimization | 10% | ~5 | `06-troubleshooting/` |
| 7 | Governance and Security | 15% | ~7 | `07-governance/` |

**Sections 2 + 3 = 43% of the exam.** That's where the hours go.

```
Ingestion + Transformation  ███████████████████████  43%
Lakeflow Jobs              ████████                 16%
Governance & Security      ████████                 15%
CI/CD                      █████                    10%
Troubleshoot/Monitor/Opt   █████                    10%
Platform                   ███                       6%
```

---

## Section 1 — Databricks Intelligence Platform (6%)

Official objectives:

- Understand the core components of the Databricks Data Intelligence Platform, such as its architecture, Delta Lake, and Unity Catalog.
- Understand Databricks Data Intelligence Platform's compute services, including their characteristics, limitations, and cost models, and select the most suitable option for each workload use case.

**Topics to cover:** control plane vs. compute plane; workspace objects (notebooks, Git folders, volumes); Delta Lake internals (transaction log, ACID, time travel, OPTIMIZE/VACUUM); Unity Catalog three-level namespace (`catalog.schema.object`); compute types — all-purpose vs. job vs. SQL warehouse (classic/pro/serverless) vs. serverless compute — with their access modes, autoscaling, startup time, and DBU cost trade-offs.

---

## Section 2 — Data Ingestion and Loading (21%)

Official objectives:

- Enable and detail data ingestion patterns, including batch, streaming, and incremental loading, and import data from sources such as local files, Lakeflow Connect standard connectors, and Lakeflow Connect managed connectors.
- Use the `COPY INTO` command to incrementally load files from cloud object storage (ADLS/S3/GCS) into Unity-Catalog–governed tables.
- Use Auto Loader with schema enforcement and schema evolution in batch modes (for example, directory listing or file notification) to land data into Unity Catalog–governed tables.
- Configure Lakeflow Connect to reliably ingest data from diverse enterprise sources into Unity Catalog–governed tables.
- Use JDBC/ODBC or REST clients in notebooks to land data into cloud storage or directly into Unity Catalog–governed tables, usually orchestrated and scheduled with Lakeflow Jobs.
- Prioritize between Auto Loader, Lakeflow Connect (standard and managed connectors), partner connectors, and other ingestion methods based on technical requirements such as data volume, ingestion frequency, data types, and governance needs with Unity Catalog.
- Ingest semi-structured and unstructured data (for example, JSON and nested data) via Lakeflow Connect and other managed connectors into Unity Catalog–governed Delta tables.

**Topics to cover:** `COPY INTO` idempotency and options vs. Auto Loader (`cloudFiles`) trade-offs; directory listing vs. file notification mode; `cloudFiles.schemaLocation`, checkpoints, `schemaEvolutionMode`, rescued data column; Lakeflow Connect standard vs. managed connectors; reading JSON/nested data and flattening it; ingestion decision matrix (volume / frequency / file count / governance).

---

## Section 3 — Data Transformation and Modeling (22%)

Official objectives:

- Implement data cleaning by reading bronze tables with PySpark/SQL, cleaning nulls, standardizing data types, and writing to new silver tables.
- Combine DataFrames with operations such as inner join, left join, broadcast join, multiple keys, cross join, union, and union all.
- Manipulate columns, rows, and table structures by adding, dropping, splitting, renaming column names, applying filters, and exploding arrays.
- Perform data deduplication operations and aggregate operations on DataFrames, such as count, approximate count distinct, and mean, summary.
- Understand the basic tuning parameters (`spark.sql.shuffle.partitions`, `spark.default.parallelism`, `spark.executor/driver.memory`, `spark.sql.autoBroadcastJoinThreshold`) and re-measure the performance.
- Understand the difference between, and how to build, Gold layer objects such as materialized views, views, streaming tables, and tables for BI and analytics teams in Unity Catalog.
- Apply data quality checks and validation rules to ensure reliable Silver and Gold datasets.

**Topics to cover:** medallion architecture (bronze/silver/gold); PySpark DataFrame API and SQL equivalents; null handling (`na.fill/drop`, `coalesce`), casting; join types and broadcast hints; `explode`, `split`, `withColumn`, `withColumnRenamed`, `drop`; `dropDuplicates` vs. `distinct`; `approx_count_distinct`, `summary()`; shuffle partition tuning and when broadcast joins kick in; view vs. materialized view vs. streaming table vs. managed table; expectations / constraints for data quality.

---

## Section 4 — Working with Lakeflow Jobs (16%)

Official objectives:

- Implement control flows (retries and conditional tasks such as branching and looping) using Lakeflow Jobs for pipeline orchestration.
- Configure common tasks (notebook, SQL query, dashboard, and pipeline tasks) and their dependencies using Lakeflow Jobs and its DAG-based task graph.
- Implement job schedules using Lakeflow Jobs with an understanding of trigger types (scheduled, file arrival, and table update).
- Choose between time-based and data-driven triggers based on data availability and pipeline dependencies.

**Topics to cover:** job → task → DAG model; task types (notebook, SQL, pipeline, dashboard, Python wheel, dbt); `depends_on`, run-if conditions, If/else condition task, For-each task; retry policies and task-level timeouts; cron schedules vs. file-arrival triggers vs. table-update triggers; job clusters vs. shared/serverless compute; alerts and notifications.

---

## Section 5 — Implementing CI/CD (10%)

Official objectives:

- Manage your code development workflow within the Databricks workspace UI, including creating and switching between branches in Databricks Git Folders (formerly Databricks Repos), committing and pushing changes, and creating pull requests using Databricks Git integration.
- Understand environment-specific configuration using Automation Bundle (formerly Databricks Asset Bundles) variables and overrides while promoting the same codebase across dev, test, and prod targets.
- Deploy Declarative Automation Bundles (formerly Databricks Asset Bundles) to package, configure, and promote Lakeflow Jobs, Lakeflow Spark Declarative Pipelines, and other workspace assets across dev, test, and prod environments.
- Understand the Databricks CLI to validate, deploy, and manage Declarative Automation Bundles (formerly Databricks Asset Bundles) and other workspace assets in automated CI/CD workflows.

**Topics to cover:** Git Folders branch/commit/PR flow in the workspace; `databricks.yml` structure — `bundle`, `resources`, `targets`, `variables`; dev vs. prod target modes; CLI commands `bundle validate` / `deploy` / `run` / `destroy`; authentication profiles; promoting one codebase across environments.

---

## Section 6 — Troubleshooting, Monitoring, and Optimization (10%)

Official objectives:

- Identify trends in job performance using the Lakeflow Jobs run history view to compare current execution times against historical baselines.
- Use the Lakeflow Jobs UI to monitor pipeline health by interpreting job statuses, viewing DAG-based task graphs to spot upstream blockers, and tracking pipeline run times and failure rates.
- Identify common performance bottlenecks such as data skew, shuffling, and disk spilling by interpreting stage-level metrics in the Spark UI.
- Understand the features of Liquid Clustering and predictive optimization.
- Diagnose cluster startup failures, library conflicts, and out-of-memory issues.

**Topics to cover:** reading the Spark UI (jobs → stages → tasks, min/median/max task metrics as a skew signal, shuffle read/write, spill to disk/memory); AQE and skew join handling; salting; Liquid Clustering vs. partitioning/Z-ORDER; predictive optimization (auto OPTIMIZE/VACUUM); run history baselines; common cluster failures (init script errors, quota/permission issues, library dependency conflicts, driver vs. executor OOM).

---

## Section 7 — Governance and Security (15%)

Official objectives:

- Differentiate between managed and external tables in Unity Catalog and perform basic operations (create, modify, delete, and convert between managed and external tables) on them.
- Configure access controls using the UI and SQL by applying `GRANT`, `REVOKE`, and `DENY` privileges to principals (users, groups, and service principals) at appropriate levels of the security hierarchy.
- Understand column-level masking and row-level security to restrict data visibility based on user groups.
- Understand Unity Catalog ABAC policies to centrally control row-level filtering and column masking for sensitive data.

**Topics to cover:** UC object hierarchy (metastore → catalog → schema → table/view/volume/function) and privilege inheritance; managed vs. external tables (storage location, `DROP` semantics, conversion); `GRANT`/`REVOKE`/`DENY`, `USE CATALOG`/`USE SCHEMA`, ownership; external locations and storage credentials; row filters and column masks (UDF-based); ABAC policies with tags; service principals; dynamic views with `current_user()` / `is_account_group_member()`.

---

## Recommended training (from the exam guide)

- **Instructor-led:** Data Engineering with Databricks
- **Self-paced** (Databricks Academy — free with a Community/Partner account):
  - Data Ingestion with Lakeflow Connect
  - Deploy Workloads with Lakeflow Jobs
  - DevOps Essentials for Data Engineering
  - Data Interoperability with Unity Catalog
  - Build Data Pipelines with Lakeflow Spark Declarative Pipelines
  - Get Started with Data Governance on Databricks

Hands-on environment: [Databricks Free Edition / Community Edition](https://www.databricks.com/learn/free-edition) — enough for notebooks, Delta, Unity Catalog basics, and Jobs.

---

## Suggested 4-week plan

| Week | Focus | Output |
|---|---|---|
| 1 | Sections 1 + 2 (27%) — platform, compute, Auto Loader, `COPY INTO`, Lakeflow Connect | Working ingestion notebook: files → bronze table, with schema evolution |
| 2 | Section 3 (22%) — PySpark transformations, medallion, gold objects, tuning params | Bronze → silver → gold pipeline with dedup, joins, quality checks |
| 3 | Sections 4 + 5 (26%) — Lakeflow Jobs orchestration, Git Folders, bundles, CLI | Multi-task job deployed via a bundle to a dev target |
| 4 | Sections 6 + 7 (25%) — Spark UI, liquid clustering, UC grants, masking/RLS | Grants + row filter/column mask exercise; Spark UI skew walkthrough; full practice exam |

**Final 3 days:** two timed 45-question mocks, review every wrong answer against the objective it maps to, and re-read this README's objective bullets as a checklist.

---

## Exam-day notes

- ~2 minutes per question; flag and move on rather than stalling.
- Questions are scenario-based ("which option meets these requirements") — read for the *constraint* (cost, latency, governance, concurrency); that constraint is usually what eliminates three answers.
- Watch for renamed features in answer choices — old names (Repos, DLT, Asset Bundles) may still appear alongside new ones.
- No test aides, no partial credit, no penalty for guessing — answer everything.

---

## Repo structure

One folder per domain; inside it, **one file per topic**, plus a cheat sheet and self-check.

```
.
├── README.md              # this file — domains, weightings, objectives, plan
├── 01-platform/           # ✅ done
│   ├── README.md                    # domain index + study order
│   ├── 01-architecture.md           # control/compute plane, account vs workspace
│   ├── 02-lakehouse.md              # lakehouse pillars, medallion
│   ├── 03-delta-lake.md             # Delta + ACID + transaction log
│   ├── 04-unity-catalog.md          # object model, managed vs external
│   ├── 05-compute-types.md          # serverless/classic/SQL warehouses, Photon
│   ├── 06-access-modes.md           # Standard vs Dedicated, Lakeguard
│   ├── 07-compute-config.md         # policies, nodes, autoscale, spot, pools
│   ├── 08-serverless-limitations.md # ⭐ highest-yield page
│   ├── 09-cost-model.md             # DBUs, cost levers
│   ├── 10-choosing-compute.md       # ⭐⭐ decision table
│   ├── CHEATSHEET.md                # 🔁 5-min pre-exam recap
│   └── SELF-CHECK.md                # 37 questions + answers
├── 02-ingestion/          # ✅ done
│   ├── README.md
│   ├── 01-ingestion-patterns.md     # batch/streaming/incremental, ETL stack layers
│   ├── 02-auto-loader.md            # ⭐ cloudFiles, checkpoints, exactly-once
│   ├── 03-schema-evolution.md       # ⭐ 5 evolution modes, _rescued_data
│   ├── 04-file-detection-modes.md   # ⭐ directory listing vs file notification
│   ├── 05-copy-into.md              # COPY INTO, idempotency
│   ├── 06-streaming-tables.md       # read_files, CREATE STREAMING TABLE
│   ├── 07-lakeflow-connect.md       # managed connectors, CDC pipeline
│   ├── 08-jdbc-rest.md              # JDBC/ODBC/REST ingestion
│   ├── 09-semi-structured.md        # JSON, VARIANT, nested data
│   ├── 10-choosing-ingestion.md     # ⭐⭐ prioritization decision table
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 50 questions + answers
├── 03-transformation/     # ✅ done
│   ├── README.md
│   ├── 01-cleaning-silver.md        # bronze→silver: nulls, type standardization
│   ├── 02-dataframe-basics.md       # select/filter/withColumn, lazy evaluation
│   ├── 03-joins-unions.md           # ⭐ 7 join types, broadcast, union vs union all
│   ├── 04-columns-rows-arrays.md    # split, explode, nested/JSON navigation
│   ├── 05-dedup-aggregation.md      # distinct vs dropDuplicates, approx_count_distinct
│   ├── 06-tuning-parameters.md      # ⭐ the 4 named configs + AQE
│   ├── 07-gold-layer-objects.md     # ⭐⭐ view vs MV vs streaming table vs table
│   ├── 08-data-quality.md           # ⭐⭐ constraints vs expectations
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 57 questions + answers
├── 04-lakeflow-jobs/      # ✅ done
│   ├── README.md
│   ├── 01-jobs-concepts.md          # job/task/trigger, compute, serverless jobs
│   ├── 02-task-types.md             # notebook, SQL, dashboard, pipeline + control flow
│   ├── 03-dependencies-dag.md       # ⭐ DAG, the 6 Run if conditions
│   ├── 04-control-flow.md           # ⭐ If/else, For each, retries
│   ├── 05-triggers-schedules.md     # ⭐ all 6 trigger types
│   ├── 06-choosing-triggers.md      # ⭐⭐ time-based vs data-driven
│   ├── 07-parameters.md             # dynamic value references, task values
│   ├── 08-monitoring-repair.md      # run views, statuses, repair (also Domain 6)
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 61 questions + answers
├── 05-cicd/               # ✅ done
│   ├── README.md
│   ├── 01-git-folders.md            # ⭐ branches, Commit & Push, PRs
│   ├── 02-bundles-intro.md          # what bundles are and deploy
│   ├── 03-databricks-yml.md         # ⭐ config structure
│   ├── 04-variables-overrides.md    # ⭐⭐ variables + precedence order
│   ├── 05-targets-modes.md          # ⭐⭐ dev vs production mode
│   ├── 06-cli-commands.md           # ⭐ validate → deploy → run
│   ├── 07-cicd-workflow.md          # end-to-end promotion, service principals
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 55 questions + answers
├── 06-troubleshooting/    # ✅ done
│   ├── README.md
│   ├── 01-jobs-monitoring.md        # run history, DAG views (recap of D4)
│   ├── 02-spark-ui.md               # navigation + diagnostic workflow
│   ├── 03-skew-shuffle-spill.md     # ⭐⭐ the three bottlenecks
│   ├── 04-liquid-clustering.md      # ⭐ CLUSTER BY, AUTO, vs partitioning
│   ├── 05-predictive-optimization.md # ⭐ OPTIMIZE/VACUUM/ANALYZE
│   ├── 06-cluster-diagnostics.md    # ⭐ startup failures, libraries, OOM
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 54 questions + answers
├── 07-governance/         # ✅ done
│   ├── README.md
│   ├── 01-managed-vs-external.md    # ⭐ DROP behavior, storage credentials
│   ├── 02-table-operations.md       # create/modify/delete/convert
│   ├── 03-security-hierarchy.md     # securables, inheritance, principals
│   ├── 04-privileges.md             # privilege types, ALL PRIVILEGES gotcha
│   ├── 05-grant-revoke-deny.md      # ⭐ syntax + the DENY/UC discrepancy
│   ├── 06-row-column-security.md    # ⭐⭐ row filters, column masks, dynamic views
│   ├── 07-abac-policies.md          # ⭐ governed tags, centralized policies
│   ├── CHEATSHEET.md
│   └── SELF-CHECK.md                # 58 questions + answers
└── practice/              # question banks, mock exams, wrong-answer log
```

Every domain folder follows the same shape: numbered topic files → `CHEATSHEET.md` → `SELF-CHECK.md`.

---

## Status: all 7 domains complete ✅

**100% of the exam outline covered** — 66 study files built from ~90 official Databricks docs pages (crawled August 2026), with every objective's wording quoted verbatim from the May 4, 2026 exam guide.

| Domain | Weight | Files | Self-check Qs |
|---|---|---|---|
| 1 · Platform | 6% | 13 | 37 |
| 2 · Ingestion | 21% | 13 | 50 |
| 3 · Transformation | 22% | 11 | 57 |
| 4 · Lakeflow Jobs | 16% | 11 | 61 |
| 5 · CI/CD | 10% | 10 | 55 |
| 6 · Troubleshooting | 10% | 9 | 54 |
| 7 · Governance | 15% | 10 | 58 |
| **Total** | **100%** | **77** | **372** |

### How to use this now

1. **Study pass** — work each domain's numbered topic files in order, heaviest domains first (3 → 2 → 4 → 7).
2. **Test yourself** — take each `SELF-CHECK.md` cold. Anything you miss, reread that topic file.
3. **Final week** — the seven `CHEATSHEET.md` files are the entire exam in ~35 minutes of reading.
4. **Exam morning** — cheat sheets only.

### The seven cheat sheets

[Platform](01-platform/CHEATSHEET.md) · [Ingestion](02-ingestion/CHEATSHEET.md) · [Transformation](03-transformation/CHEATSHEET.md) · [Lakeflow Jobs](04-lakeflow-jobs/CHEATSHEET.md) · [CI/CD](05-cicd/CHEATSHEET.md) · [Troubleshooting](06-troubleshooting/CHEATSHEET.md) · [Governance](07-governance/CHEATSHEET.md)

### Deep dives — `deep-dives/`

[`deep-dives/`](deep-dives/) holds *"but how does that actually work?"* answers — mechanics behind things the study notes state as facts.

⚠️ **None of it is required for the exam.** The domain folders are exam-scoped and stay **complete without these pages**; deep dives are additive, never load-bearing. They live outside the domain folders because they're usually cross-cutting, and because engine internals dilute a folder whose contract is *"what you need for N% of the exam."*

| # | Deep dive | Extends |
|---|---|---|
| 1 | [MV incremental refresh](deep-dives/01-mv-incremental-refresh.md) — row tracking, Enzyme, duplicates, SCD Type 1 | Domain 3 |

### Runnable code — `lakehouse/`

[`lakehouse/`](lakehouse/) is a **single Databricks bundle project** holding working code for every ingestion pattern, plus the CI/CD machinery that promotes it dev → test → prod. It grows as later domains are covered.

```
lakehouse/
├── databricks.yml              # variables + dev/test/prod targets
├── resources/                  # jobs, pipelines, schemas, volumes
├── src/setup/                  # bootstrap + 3-wave sample data generator
├── src/ingestion/              # ⬅ Domain 2
│   ├── autoloader/               cloudFiles · read_files · streaming tables · pipeline
│   ├── copy_into/                idempotent SQL loading
│   ├── lakeflow_connect/         managed connectors
│   └── jdbc/                     3 approaches, incl. serverless-safe
├── ci/                         # sample GitHub Actions (not activated)
└── docs/PROMOTION-RUNBOOK.md   # UI → code, and the UC connection gap
```

Code lives in **one project rather than inside each domain folder** because a bundle needs exactly one `databricks.yml` at a project root — seven per-domain bundles couldn't reference each other. Markdown stays per-domain; the [project README](lakehouse/README.md) carries the domain→code map.

⚠️ **Schema-validated but not executed against a live workspace.** Expect to fix small things on first run.

### Practice exams

[`practice-exam/`](practice-exam/) holds **two full-length 45-question mocks** following the official domain weighting, with questions and answer keys in separate files so you can sit them cold.

| File | Purpose |
|---|---|
| [`exam-1.md`](practice-exam/exam-1.md) / [`exam-1-answers.md`](practice-exam/exam-1-answers.md) | 45 Qs + explained key |
| [`exam-2.md`](practice-exam/exam-2.md) / [`exam-2-answers.md`](practice-exam/exam-2-answers.md) | 45 Qs + explained key |
| [`WRONG-ANSWER-LOG.md`](practice-exam/WRONG-ANSWER-LOG.md) | Score tracker, per-domain breakdown, confusion checklist |

All **5 official sample questions** from the exam guide are included and marked `[OFFICIAL]`. The remaining 85 are written from the documentation — good practice at scenario reasoning, but **not real exam items and not a score predictor**.

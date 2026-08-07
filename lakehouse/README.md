# Lakehouse Lab

A **single, growing Databricks project** — one bundle, one `databricks.yml`, deployable to dev/test/prod. The markdown domain folders in this repo are exam-syllabus divisions; this is the code that cuts across them.

> **Why one project instead of code inside each domain folder?** A bundle requires exactly one `databricks.yml` at a project root. Seven per-domain bundles couldn't reference each other, which defeats the "one codebase, many targets" model. Real pipelines cross domains anyway: ingestion writes bronze → transformation reads it → a job orchestrates → governance grants on it → CI/CD ships it.

## Status

| Area | Domain | State |
|---|---|---|
| `src/setup/` | — | ✅ Built |
| `src/ingestion/` | 2 (21%) | ✅ Built |
| `src/transformation/` | 3 (22%) | ⬜ Later |
| `src/governance/` | 7 (15%) | ⬜ Later |

## Layout

```
lakehouse/
├── databricks.yml                  ← the bundle: variables + dev/test/prod targets
├── resources/                      ← bundle resource YAML
│   ├── catalog-schemas-volumes.yml     schemas + volumes
│   ├── job-ingestion.yml               the DAG (also a Domain 4 tour)
│   ├── pipeline-autoloader.yml         declarative pipeline
│   └── pipeline-lakeflow-connect.yml   managed connectors (commented)
├── src/
│   ├── setup/
│   │   ├── bootstrap.sql               run once: creates the catalog
│   │   └── generate_sample_data.py     3 waves of deliberate test data
│   └── ingestion/
│       ├── autoloader/                 4 surfaces, one engine
│       ├── copy_into/                  idempotent SQL loading
│       ├── lakeflow_connect/           managed connectors
│       ├── jdbc/                       3 approaches
│       └── verify_counts.py            assertions
├── connections/                    ← UC connections: the bit bundles CAN'T deploy
│   ├── bootstrap-connections.sh        idempotent, runs BEFORE bundle deploy
│   └── templates/                      request bodies, credentials from env
├── ci/github-actions-deploy.yml    ← SAMPLE, deliberately not in .github/
└── docs/PROMOTION-RUNBOOK.md       ← UI → code, and the connection gap
```

⚠️ **Deployment order matters:** `connections/bootstrap-connections.sh <target>` must run **before** `databricks bundle deploy`, because a pipeline whose `connection_name` doesn't resolve will fail to deploy.

## Ingestion patterns → files

Your original seven items, mapped to where they actually live:

| Pattern | Where | Note |
|---|---|---|
| **Auto Loader** | [`src/ingestion/autoloader/`](src/ingestion/autoloader/) | The engine |
| **cloudFiles** | `autoloader/a_pyspark_cloudfiles.py` | Auto Loader's Python API — *same thing* |
| **read_files** | `autoloader/b_sql_read_files.sql` | Auto Loader's SQL surface |
| **Streaming tables** | `autoloader/c_streaming_table.sql` | Declarative object over `read_files` |
| **COPY INTO** | [`src/ingestion/copy_into/`](src/ingestion/copy_into/) | Independent, idempotent |
| **Lakeflow Connect** | [`src/ingestion/lakeflow_connect/`](src/ingestion/lakeflow_connect/) | Managed connectors |
| **JDBC** | [`src/ingestion/jdbc/`](src/ingestion/jdbc/) | 3 approaches |

The first four are **one engine at four altitudes**, which is why they share a folder — see [`src/ingestion/autoloader/README.md`](src/ingestion/autoloader/README.md).

## Getting started

**Prerequisites:** Databricks CLI 0.205+ (this project was validated against v1.11.0), a Unity Catalog–enabled workspace, and `CREATE SCHEMA` on a catalog.

```bash
# 1. Create the catalog once (needs CREATE CATALOG on the metastore)
#    Run src/setup/bootstrap.sql in a SQL editor.

# 2. Point the bundle at it
cd lakehouse
databricks bundle validate --target dev

# 3. Deploy
databricks bundle deploy --target dev

# 4. Generate sample data and ingest
databricks bundle run ingestion_lab --target dev
```

Tear down with `databricks bundle destroy --target dev`.

## The learning sequence

The waves are designed to make specific behaviours observable:

```
generate wave=reset   →  clean slate
generate wave=1       →  10 clean rows
   run an ingest      →  10 rows
   run it AGAIN       →  still 10          ← exactly-once, tracked by file path
generate wave=2       →  +10 rows, 2 malformed
   run an ingest      →  20 rows, 2 in _rescued_data   ← nothing dropped
generate wave=3       →  +5 rows, NEW COLUMN
   run an ingest      →  FAILS: UnknownFieldException  ← by design
   run it again       →  25 rows, promo_code present   ← evolved schema
```

That failure is not a bug — it's how Auto Loader hands you the evolved schema. In production a **job retry policy** makes the restart automatic, which is why Domain 2's schema evolution and Domain 4's retries are really one topic.

## Two things worth knowing before you start

**Serverless-first, with flagged exceptions.** Most of this runs on serverless. Anything that can't — file notification mode, raw inline JDBC — says so inline and explains why.

**Cost.** Everything here is small-data and disposable. The one exception is the Lakeflow Connect **CDC gateway**, which runs on *classic compute continuously* — that's why `pipeline-lakeflow-connect.yml` ships commented out rather than deployable.

## What's verified vs. what isn't

| Check | Status |
|---|---|
| YAML parses | ✅ |
| Python compiles | ✅ |
| CLI loads all resources | ✅ jobs, pipelines, schemas, volumes |
| Validates against the official bundle JSON schema | ✅ 0 violations |
| **Executed against a live workspace** | ❌ **Not tested** — no workspace available here |

Treat the code as carefully-built and schema-valid, but expect to fix small things on first run. `bundle validate --target dev` against your real workspace is the honest first step.

## Domain → code map

| Domain | Study notes | Code |
|---|---|---|
| 1 · Platform | [`../de-associate/01-platform/`](../de-associate/01-platform/) | Serverless constraints noted throughout |
| 2 · Ingestion | [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) | [`src/ingestion/`](src/ingestion/) |
| 3 · Transformation | [`../de-associate/03-transformation/`](../de-associate/03-transformation/) | `d_pipeline_autoloader.py` (silver/gold) |
| 4 · Lakeflow Jobs | [`../de-associate/04-lakeflow-jobs/`](../de-associate/04-lakeflow-jobs/) | [`resources/job-ingestion.yml`](resources/job-ingestion.yml) |
| 5 · CI/CD | [`../de-associate/05-cicd/`](../de-associate/05-cicd/) | [`databricks.yml`](databricks.yml) · [`docs/PROMOTION-RUNBOOK.md`](docs/PROMOTION-RUNBOOK.md) |
| 6 · Troubleshooting | [`../de-associate/06-troubleshooting/`](../de-associate/06-troubleshooting/) | `verify_counts.py` |
| 7 · Governance | [`../de-associate/07-governance/`](../de-associate/07-governance/) | [`src/setup/bootstrap.sql`](src/setup/bootstrap.sql) grants |

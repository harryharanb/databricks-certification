# Lakeflow Connect — managed connectors

> ⚠️ **This is the one folder that is deployable but not runnable in the lab.** Every other ingestion pattern here works end-to-end against generated sample files. Managed connectors need a real Salesforce/SQL Server/Oracle instance and live credentials, so the YAML ships commented out with clear placeholders.
>
> It's included anyway because the exam objective is explicit about configuring Lakeflow Connect — and because the CI/CD gap it exposes is the most interesting thing in the whole promotion story.

| File | What it is |
|---|---|
| `a_create_connection.sql` | `CREATE CONNECTION` for Salesforce and SQL Server — **the part a bundle can't deploy** |
| `b_create_pipeline.py` | Gateway + ingestion pipeline via the **Databricks SDK** (`databricks-sdk`) — the imperative alternative to the YAML below. There's no SQL DDL for pipelines, and no "Spark API" for this either — creating a pipeline is a control-plane operation, not a Spark computation. |
| [`../../../resources/pipeline-lakeflow-connect.yml`](../../../resources/pipeline-lakeflow-connect.yml) | The pipeline resources, with `ingestion_definition` and `gateway_definition` — the **declarative** path, what this project actually deploys with |

## What managed connectors do for you

Auth · CDC · edge-case handling · long-term API maintenance · automated retries · automated schema evolution — all handled, under Unity Catalog governance, on serverless compute.

They sit at the **top of the ETL stack**, and the governing rule is *start with the most managed layer* and only drop down when your requirements exceed it.

## Two shapes

**SaaS connectors — three components, no gateway, fully serverless:**

```
Connection (UC securable)
   └─→ Ingestion pipeline (SERVERLESS)
          └─→ Destination = streaming tables
```

**Database CDC connectors — five components, gateway added:**

```
Connection (UC securable)
   └─→ Ingestion gateway    ← CLASSIC compute, runs CONTINUOUSLY
   │                          (must capture changes before the source
   │                           truncates its change logs)
   └─→ Staging storage      ← UC volume, auto-purged after 30 days
          └─→ Ingestion pipeline  ← SERVERLESS compute
                 └─→ Destination = streaming tables
```

**The compute split is the thing to remember: gateway = classic, pipeline = serverless.** Managed CDC connectors exist for exactly four databases — **MySQL, PostgreSQL, SQL Server, Oracle**.

That continuously-running classic gateway is also why this folder isn't left enabled: it would bill around the clock in a study repo.

## ⚠️ Two constraints from the bundle schema

**1. `ingestion_definition` is mutually exclusive with `libraries`, `schema`, `target`, and `catalog`.**

Managed ingestion pipelines declare destinations *inside each object entry* (`destination_catalog`, `destination_schema`, `destination_table`) instead. Adding a top-level `catalog:` alongside `ingestion_definition:` fails validation.

**2. `gateway_definition` fields are Private Preview**, and `connection_id` is deprecated in favour of `connection_name`.

## ⚠️ The CI/CD gap — connections can't be bundled

`connections` is **not** a supported bundle resource type. Verified against `bundle/schema/jsonschema.json` in `databricks/cli`: 33 resource types exist and none is `connections`.

So a connection created in Catalog Explorer **cannot be promoted to prod by `bundle deploy`**. The pipeline that *uses* it can be; the connection itself can't.

| Option | Trade-off | Use for |
|---|---|---|
| Terraform `databricks_connection` | Most declarative; adds a second tool | **prod** |
| `databricks connections create` in the CI job | Stays CLI-only; imperative | **dev/test** |
| `CREATE CONNECTION IF NOT EXISTS` as a bundle-deployed SQL task | Self-contained; credentials must come from secrets | small teams |

Full treatment in [`../../../docs/PROMOTION-RUNBOOK.md`](../../../docs/PROMOTION-RUNBOOK.md).

Because connections live outside the bundle, they don't get variable substitution — name them per environment (`salesforce_dev` / `salesforce_test` / `salesforce_prod`) and point the bundle variable at the right one per target.

## Study notes

- [`../../../../de-associate/02-ingestion/07-lakeflow-connect.md`](../../../../de-associate/02-ingestion/07-lakeflow-connect.md)
- [`../../../../de-associate/02-ingestion/10-choosing-ingestion.md`](../../../../de-associate/02-ingestion/10-choosing-ingestion.md)

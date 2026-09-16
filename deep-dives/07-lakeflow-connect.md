# Lakeflow Connect — database CDC architecture end to end

> ### 📎 Partly exam material
>
> **The five CDC-connector components — Connection → Ingestion gateway → Staging
> storage → Ingestion pipeline → Destination tables — are Associate Domain 2
> scope** (objective 2.7), and
> [`../de-associate/02-ingestion/07-lakeflow-connect.md`](../de-associate/02-ingestion/07-lakeflow-connect.md)
> is **complete for the exam** without this page.
>
> Beyond it: the whole architecture in **one picture** — source database, network
> path, and every UC-governed component together — why the "bronze" destination
> tables are already **SCD-merged rather than a raw event log**, the bundle-schema
> constraints that only show up when you actually try to deploy this, and where
> the working (but not-runnable-in-this-lab) code lives.

**Extends:** [`../de-associate/02-ingestion/07-lakeflow-connect.md`](../de-associate/02-ingestion/07-lakeflow-connect.md) · related: [`../lakehouse/resources/pipeline-lakeflow-connect.yml`](../lakehouse/resources/pipeline-lakeflow-connect.yml), [`../lakehouse/src/ingestion/lakeflow_connect/README.md`](../lakehouse/src/ingestion/lakeflow_connect/README.md), [`../lakehouse/connections/README.md`](../lakehouse/connections/README.md), [`04-streaming-tables.md`](04-streaming-tables.md) §5 (`AUTO CDC` — what the ingestion pipeline does internally, so you don't hand-write it)

---

The question this answers: *what does this actually look like end to end — source database to a queryable bronze table — and what are all the moving pieces?*

---

## 1. The architecture, in one picture ⭐

```
                                   SOURCE DATABASE
                                (SQL Server / MySQL /
                                 PostgreSQL / Oracle)
                            ┌───────────────────────────┐
                            │  native change log         │
                            │  (CDC tables / binlog /    │
                            │   WAL / redo log)          │
                            └─────────────┬───────────────┘
                                          │
                        Network path: VPN, ExpressRoute,
                        Direct Connect, VPC/VNet peering,
                        or public endpoint (cross-cloud OK)
                                          │
                                          ▼
     ┌──────────────────────────────────────────────────────────────────┐
     │  UNITY CATALOG                                                    │
     │                                                                    │
     │   ┌─────────────┐                                                 │
     │   │ CONNECTION  │  UC securable object — holds source auth        │
     │   │             │  creds. NOT bundle-deployable (Terraform / CLI  │
     │   │             │  / SQL / SDK / UI — created BEFORE bundle       │
     │   │             │  deploy, referenced by name from the pipeline)  │
     │   └──────┬──────┘                                                 │
     │          │ connection_name                                       │
     │          ▼                                                        │
     │   ┌───────────────────────────┐                                  │
     │   │  INGESTION GATEWAY         │  ⭐ CLASSIC compute              │
     │   │                            │  Runs CONTINUOUSLY in YOUR       │
     │   │  reads the change log,     │  workspace — must capture        │
     │   │  writes raw change         │  changes before the source        │
     │   │  events out                │  truncates its own change log     │
     │   └──────┬─────────────────────┘                                  │
     │          │                                                        │
     │          ▼                                                        │
     │   ┌───────────────────────────┐                                  │
     │   │  STAGING STORAGE           │  A UC VOLUME                     │
     │   │                            │  Temp holding area for extracted │
     │   │  gateway_storage_catalog / │  change data                     │
     │   │  _schema / _name           │  ⭐ auto-purged after 30 DAYS    │
     │   └──────┬─────────────────────┘                                  │
     │          │                                                        │
     │          ▼                                                        │
     │   ┌───────────────────────────┐                                  │
     │   │  INGESTION PIPELINE        │  ⭐ SERVERLESS compute           │
     │   │                            │  Applies changes incrementally — │
     │   │  ingestion_gateway_id  ←── refs the gateway, not the          │
     │   │  table_configuration:      connection, directly               │
     │   │    scd_type: SCD_TYPE_1/2  Internally does what a hand-written│
     │   │                            AUTO CDC flow would do — you don't │
     │   │                            write KEYS/SEQUENCE BY yourself    │
     │   └──────┬─────────────────────┘                                  │
     │          │                                                        │
     │          ▼                                                        │
     │   ┌───────────────────────────┐                                  │
     │   │  DESTINATION TABLES        │  STREAMING TABLES (bronze)       │
     │   │  catalog.bronze_schema.*   │  Delta, already current-state    │
     │   │                            │  (Type 1) or full-history        │
     │   │                            │  (Type 2) per table              │
     │   └───────────────────────────┘                                  │
     │                                                                    │
     └──────────────────────────────────────────────────────────────────┘
```

| # | Component | Compute | Notes |
|---|---|---|---|
| 1 | **Connection** | — | UC securable holding credentials. The one piece **a bundle cannot deploy** — `connections` isn't a supported DAB resource type (verified against `bundle/schema/jsonschema.json`: 33 resource types, none named `connections`), so it must exist before `bundle deploy` runs, and the pipeline only references it by name. Full treatment: [`../lakehouse/connections/README.md`](../lakehouse/connections/README.md). |
| 2 | **Ingestion gateway** | ⭐ **Classic**, continuous | The only classic-compute, always-on piece in the whole stack — it exists purely to outrun the source's change-log retention window. Also why it's not left enabled in a study repo: it bills around the clock. |
| 3 | **Staging storage** | — | A plain UC Volume, not a table. Auto-purged after 30 days — a relay, not a landing zone you'd query directly. |
| 4 | **Ingestion pipeline** | ⭐ **Serverless** | Does the actual merge into the destination. `table_configuration.scd_type` is set *here*, inside the managed pipeline — not as a separate downstream `AUTO CDC` flow you write yourself. |
| 5 | **Destination tables** | — | Always streaming tables, always UC-governed. |

For contrast, the SaaS-connector shape (Salesforce, Workday, etc.) is three components with no gateway — everything serverless, since there's no change log to tail. Full comparison already in the domain file; not repeated here.

---

## 2. "Bronze" here doesn't mean a raw event log ⭐⭐

This is the part the domain file doesn't spell out, and it's easy to assume otherwise coming from a hand-built medallion pipeline.

Because `table_configuration.scd_type` is applied **inside** the managed ingestion pipeline, what lands in the destination is already **merged, current-state data (Type 1) or full versioned history (Type 2)** — not an untouched, append-only stream of raw change events the way a hand-built bronze layer usually is.

```sql
table_configuration:
  scd_type: SCD_TYPE_2        # keep history
```

is doing the equivalent of:

```sql
CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
FROM STREAM(customer_changes)
KEYS (customer_id)
SEQUENCE BY updated_at
STORED AS SCD TYPE 2;
```

— see [`04-streaming-tables.md` §5](04-streaming-tables.md#5-auto-cdc-into-supplies-the-merge-) — except you never write the `KEYS`/`SEQUENCE BY`/`STORED AS` clauses yourself. Lakeflow Connect has already made the CDC-merge decision for you, per table, at ingestion time.

⭐ **The practical consequence**: "bronze" in this context means *"raw from the source, not yet business-transformed,"* **not** *"immutable event stream you can replay/reprocess differently later."* If you need the untouched change-event log as well — e.g. to feed a different downstream aggregation, or to preserve every intermediate state a Type-1 table would have overwritten — that's not what this component gives you. You'd be back to a manually-built Kafka- or `read_files`-based bronze layer with your own `AUTO CDC` flow for that use case, choosing the SCD type yourself instead of delegating it to `table_configuration`.

---

## 3. Constraints that only show up when you actually deploy this ⚠️

From the working (commented-out, non-runnable-in-this-lab) config in [`../lakehouse/resources/pipeline-lakeflow-connect.yml`](../lakehouse/resources/pipeline-lakeflow-connect.yml):

- ⚠️ **`ingestion_definition` is mutually exclusive with `libraries`, `schema`, `target`, and `catalog`** at the top level of the pipeline resource. Managed ingestion pipelines declare destinations *inside each object entry* (`destination_catalog`, `destination_schema`, `destination_table`) instead — adding a top-level `catalog:` alongside `ingestion_definition:` fails bundle validation.
- ⚠️ **`gateway_definition` fields are Private Preview**, and `connection_id` is deprecated in favour of `connection_name`.
- The ingestion pipeline references the gateway (`ingestion_gateway_id`), not the connection directly — the connection is the gateway's dependency, one hop removed from the pipeline itself.

The connection-bootstrapping problem (six ways to create one, why Terraform for prod vs. CLI for dev/test, and the CI ordering requirement) is its own well-documented topic — see [`../lakehouse/connections/README.md`](../lakehouse/connections/README.md) rather than repeating it here.

---

## 4. Setting it up: SQL, SDK, and what "Spark API" doesn't mean here ⭐

Three of the five components are objects with a creation API; two aren't:

| Component | SQL? | Programmatic (SDK)? | Declarative (DAB YAML)? |
|---|---|---|---|
| **Connection** | ✅ `CREATE CONNECTION` | ✅ `w.connections.create(...)` | ❌ Not a bundle resource type |
| **Gateway pipeline** | ❌ No DDL | ✅ `w.pipelines.create(gateway_definition=...)` | ✅ `resources/*.yml` |
| **Ingestion pipeline** | ❌ No DDL | ✅ `w.pipelines.create(ingestion_definition=...)` | ✅ `resources/*.yml` |

⚠️ **"Spark API" doesn't apply to the gateway or the ingestion pipeline.** Creating either is a **control-plane / workspace-management operation** — there's no PySpark DataFrame form of it the way there is for reading a table or running a transformation. The programmatic option is the **Databricks SDK** (`databricks-sdk`'s `WorkspaceClient`), which drives the same Pipelines REST API the CLI and the DAB YAML both use underneath — not `pyspark.sql`.

**SQL — the connection only**, from [`../lakehouse/src/ingestion/lakeflow_connect/a_create_connection.sql`](../lakehouse/src/ingestion/lakeflow_connect/a_create_connection.sql):

```sql
CREATE CONNECTION IF NOT EXISTS sqlserver_prod
TYPE SQLSERVER
OPTIONS (
  host     'sqlserver.internal.example.com',
  port     '1433',
  user     secret('lakehouse_scope', 'sqlserver_user'),
  password secret('lakehouse_scope', 'sqlserver_password')
)
COMMENT 'SQL Server CDC source for Lakeflow Connect';
```

**SDK — gateway and ingestion pipeline**, from [`../lakehouse/src/ingestion/lakeflow_connect/b_create_pipeline.py`](../lakehouse/src/ingestion/lakeflow_connect/b_create_pipeline.py), with field names verified against `databricks-sdk-py`'s `service/pipelines.py` rather than guessed:

```python
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.pipelines import (
    IngestionConfig, IngestionGatewayPipelineDefinition,
    IngestionPipelineDefinition, SchemaSpec,
    TableSpecificConfig, TableSpecificConfigScdType,
)

w = WorkspaceClient()

# 1. Gateway — references the connection, not the other way round
gateway = w.pipelines.create(
    name="sqlserver_gateway_dev",
    gateway_definition=IngestionGatewayPipelineDefinition(
        connection_name="sqlserver_dev",
        gateway_storage_catalog="main",
        gateway_storage_schema="bronze",
        gateway_storage_name="sqlserver_staging",
    ),
)

# 2. Ingestion pipeline — references the GATEWAY by id, not the connection
ingest = w.pipelines.create(
    name="sqlserver_ingest_dev",
    ingestion_definition=IngestionPipelineDefinition(
        ingestion_gateway_id=gateway.pipeline_id,
        objects=[IngestionConfig(schema=SchemaSpec(
            source_catalog="SalesDB", source_schema="dbo",
            destination_catalog="main", destination_schema="bronze",
        ))],
        table_configuration=TableSpecificConfig(scd_type=TableSpecificConfigScdType.SCD_TYPE_2),
    ),
    continuous=False, development=False,
)
```

Two things worth noticing against the diagram in §1:

- ⭐ **The reference chain is Connection ← Gateway ← Ingestion pipeline, not a flat fan-out from the connection.** The ingestion pipeline never sees the connection name — only the gateway's `pipeline_id`.
- ⚠️ **The SDK enforces the same mutual exclusivity the bundle schema does**: `PipelinesAPI.create`'s own docstring states `ingestion_definition` "cannot be used with the 'libraries', 'schema', 'target', or 'catalog' settings" — the same §3 constraint, independent of which of the three creation paths you use.

**Declarative (DAB YAML)** — already checked in and documented at [`../lakehouse/resources/pipeline-lakeflow-connect.yml`](../lakehouse/resources/pipeline-lakeflow-connect.yml); not repeated here. Prefer it for anything that should be promoted dev → test → prod through normal CI/CD — the SDK path is for one-off scripting, notebooks, or programmatic reconfiguration outside a bundle's lifecycle.

---

## 🔑 Takeaways

- ⭐⭐ **Five components for database CDC: Connection → Ingestion gateway (classic, continuous) → Staging storage (UC volume, 30-day purge) → Ingestion pipeline (serverless) → Destination (streaming tables)**
- ⭐ **The gateway is the only always-on classic-compute piece** — it exists solely to outrun the source's change-log retention window
- ⭐⭐ **The destination is already SCD-merged, not a raw event log** — `table_configuration.scd_type` does what a hand-written `AUTO CDC … STORED AS SCD TYPE 1|2` flow would do, chosen once per table at ingestion time
- ⚠️ **`ingestion_definition` can't combine with top-level `catalog`/`schema`/`target`/`libraries`** — destinations live inside each object entry instead
- **Connections are the one piece a bundle can't deploy** — must exist before `bundle deploy`, referenced by name, not created by the bundle itself
- SaaS connectors drop the gateway entirely (three components, fully serverless) — no change log to tail
- ⭐ **Only the connection has a SQL creation path.** The gateway and ingestion pipeline have none — SDK (imperative) or DAB YAML (declarative) only
- ⚠️ **There is no "Spark API" for creating a gateway or ingestion pipeline** — it's a control-plane operation; the Databricks SDK, not `pyspark.sql`, is the programmatic path
- ⭐ **Reference chain: connection ← gateway ← ingestion pipeline** — the ingestion pipeline points at the gateway's ID, never the connection directly

---

## What could not be verified

- ⚠️ **The exact format of data written to staging storage** (raw change events vs. some intermediate serialized form) isn't specified by the domain file or the working config — both describe staging as "temporarily stores extracted data" without detail on its shape. Not something to reason about or query directly given the 30-day auto-purge and its role as an internal relay, but worth flagging as unconfirmed rather than assumed.
- ⚠️ **Whether the ingestion pipeline's internal CDC-merge logic has the same `SEQUENCE BY`-style out-of-order guarantees as a hand-written `AUTO CDC` flow** is inferred from the stated equivalence ("automated schema evolution," "efficient incremental reads") rather than confirmed against an explicit documented guarantee. Reasoned from the domain file's framing, not doc-quoted.

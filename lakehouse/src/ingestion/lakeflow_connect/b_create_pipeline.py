# =============================================================================
# Lakeflow Connect — gateway + ingestion pipeline via the Databricks SDK
#
# !! DEPLOYABLE-SHAPED BUT NOT RUNNABLE IN THIS LAB !!
#
# Same reason as a_create_connection.sql and resources/pipeline-lakeflow-connect.yml:
# this needs a real SQL Server instance and a live UC connection. Field names
# below are verified against databricks-sdk-py's
# databricks/sdk/service/pipelines.py (IngestionGatewayPipelineDefinition,
# IngestionPipelineDefinition, SchemaSpec, TableSpecificConfig) -- not guessed.
#
# WHY THIS FILE EXISTS AT ALL
#
# `connections` can be created from SQL (a_create_connection.sql) or the CLI
# (bootstrap-connections.sh). Pipelines -- the gateway AND the ingestion
# pipeline -- cannot be created from plain SQL; there is no `CREATE PIPELINE`
# DDL. Your choices for those two objects are: the DAB YAML already checked in
# at resources/pipeline-lakeflow-connect.yml (declarative, what this project
# actually deploys with), or imperative creation via the SDK/REST/CLI shown
# here. This file is the SDK path -- useful for one-off scripting, notebooks,
# or anything that needs to create/reconfigure a pipeline programmatically
# rather than through `bundle deploy`.
#
# There is no "Spark API" equivalent of this step. Creating a gateway or an
# ingestion pipeline is a CONTROL-PLANE / workspace-management operation, not
# a Spark computation -- it has no PySpark DataFrame form the way reading a
# table or running a transformation does. The SDK (databricks-sdk) is the
# programmatic path; it talks to the same Pipelines REST API the CLI and the
# DAB YAML both drive underneath.
#
# ORDER MATTERS:
#   1. Connection must already exist (a_create_connection.sql, or
#      bootstrap-connections.sh)
#   2. Gateway pipeline first -- the ingestion pipeline references its ID
#   3. Ingestion pipeline second
# =============================================================================

from databricks.sdk import WorkspaceClient
from databricks.sdk.service.pipelines import (
    IngestionConfig,
    IngestionGatewayPipelineDefinition,
    IngestionPipelineDefinition,
    SchemaSpec,
    TableSpecificConfig,
    TableSpecificConfigScdType,
)

w = WorkspaceClient()  # picks up auth the same way the CLI does — profile / env / OAuth

CATALOG = "main"
BRONZE_SCHEMA = "bronze"
SQLSERVER_CONNECTION = "sqlserver_dev"  # must already exist — see a_create_connection.sql

# -----------------------------------------------------------------------------
# 1. Gateway pipeline — classic compute, runs continuously.
#
# Mirrors resources/pipeline-lakeflow-connect.yml's `sqlserver_gateway` block.
# `gateway_definition` fields are Private Preview per Databricks' own docs —
# same caveat as the YAML version.
# -----------------------------------------------------------------------------
gateway = w.pipelines.create(
    name="sqlserver_gateway_dev",
    gateway_definition=IngestionGatewayPipelineDefinition(
        connection_name=SQLSERVER_CONNECTION,
        gateway_storage_catalog=CATALOG,
        gateway_storage_schema=BRONZE_SCHEMA,
        gateway_storage_name="sqlserver_staging",
    ),
)
print(f"gateway pipeline id: {gateway.pipeline_id}")

# -----------------------------------------------------------------------------
# 2. Ingestion pipeline — serverless compute, references the gateway by ID
#    (not the connection directly — same indirection as the YAML).
#
# `table_configuration.scd_type` is where the CDC-merge behaviour is chosen —
# this is what a hand-written `AUTO CDC ... STORED AS SCD TYPE 2` flow would
# otherwise do; see deep-dives/07-lakeflow-connect.md §2.
# -----------------------------------------------------------------------------
ingest = w.pipelines.create(
    name="sqlserver_ingest_dev",
    ingestion_definition=IngestionPipelineDefinition(
        ingestion_gateway_id=gateway.pipeline_id,
        objects=[
            IngestionConfig(
                schema=SchemaSpec(
                    source_catalog="SalesDB",
                    source_schema="dbo",
                    destination_catalog=CATALOG,
                    destination_schema=BRONZE_SCHEMA,
                )
            )
        ],
        table_configuration=TableSpecificConfig(scd_type=TableSpecificConfigScdType.SCD_TYPE_2),
    ),
    continuous=False,
    development=False,
    # NOTE: catalog / schema / target / libraries are NOT set here — the SDK
    # enforces the same mutual-exclusivity the bundle JSON schema does:
    # "These settings cannot be used with the 'libraries', 'schema', 'target',
    # or 'catalog' settings" (from PipelinesAPI.create's own docstring).
)
print(f"ingestion pipeline id: {ingest.pipeline_id}")

# -----------------------------------------------------------------------------
# Teardown (uncomment to use)
# -----------------------------------------------------------------------------
# w.pipelines.delete(ingest.pipeline_id)
# w.pipelines.delete(gateway.pipeline_id)

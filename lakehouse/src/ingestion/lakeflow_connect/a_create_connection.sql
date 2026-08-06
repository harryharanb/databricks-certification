-- =============================================================================
-- Unity Catalog CONNECTION objects — the part a bundle cannot deploy
--
-- A connection is a Unity Catalog SECURABLE OBJECT that stores authentication
-- credentials for a source system. Both Lakeflow Connect managed connectors
-- and UC JDBC connections need one.
--
-- !! THE CI/CD GAP !!
--
-- `connections` is NOT a supported bundle resource type. Verified against
-- bundle/schema/jsonschema.json in databricks/cli: 33 resource types exist
-- (catalogs, schemas, volumes, jobs, pipelines, sql_warehouses,
-- external_locations, secret_scopes, clusters, ...) and NONE of them is
-- `connections`.
--
-- So a connection you create in Catalog Explorer CANNOT be promoted to prod by
-- `databricks bundle deploy`. It has to be created out of band. Three options,
-- compared in docs/PROMOTION-RUNBOOK.md:
--
--   1. Terraform  `databricks_connection`      most declarative  <- prod
--   2. CLI        `databricks connections create` in the CI job  <- dev/test
--   3. SQL        this file, run as a bundle-deployed job task
--
-- ALWAYS pull credentials from a secret scope. Never inline them in SQL that
-- ends up in Git.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Privileges needed
--   CREATE CONNECTION on the metastore  (to create)
--   USE CONNECTION                      (to reference it from a pipeline)
-- -----------------------------------------------------------------------------

-- =============================================================================
-- 1. SaaS connector — Salesforce
--
-- Feeds a managed SaaS ingestion pipeline. SaaS connectors have no gateway:
-- connection -> ingestion pipeline (serverless) -> streaming tables.
-- =============================================================================
CREATE CONNECTION IF NOT EXISTS salesforce_prod
TYPE SALESFORCE
OPTIONS (
  host          'https://myorg.my.salesforce.com',
  client_id     secret('lakehouse_scope', 'sf_client_id'),
  client_secret secret('lakehouse_scope', 'sf_client_secret'),
  oauth_scope   'api refresh_token'
)
COMMENT 'Salesforce source for Lakeflow Connect managed ingestion';

-- =============================================================================
-- 2. Database CDC connector — SQL Server
--
-- Feeds a gateway pipeline (classic compute, runs continuously) plus an
-- ingestion pipeline (serverless). Managed CDC connectors exist for exactly
-- four databases: MySQL, PostgreSQL, SQL Server and Oracle.
-- =============================================================================
CREATE CONNECTION IF NOT EXISTS sqlserver_prod
TYPE SQLSERVER
OPTIONS (
  host     'sqlserver.internal.example.com',
  port     '1433',
  user     secret('lakehouse_scope', 'sqlserver_user'),
  password secret('lakehouse_scope', 'sqlserver_password')
)
COMMENT 'SQL Server CDC source for Lakeflow Connect';

-- =============================================================================
-- 3. Grants
--
-- Grant to GROUPS, not individual users. For anything that runs unattended,
-- the principal should be a SERVICE PRINCIPAL -- referenced by its
-- applicationId, not a display name.
-- =============================================================================
-- GRANT USE CONNECTION ON CONNECTION salesforce_prod TO `data-engineering`;
-- GRANT USE CONNECTION ON CONNECTION sqlserver_prod  TO `data-engineering`;

-- =============================================================================
-- 4. Inspect
-- =============================================================================
SHOW CONNECTIONS;
-- DESCRIBE CONNECTION salesforce_prod;
-- SHOW GRANTS ON CONNECTION salesforce_prod;

-- =============================================================================
-- 5. Environment-specific naming
--
-- Because connections live outside the bundle, they do not get the bundle's
-- dev/test/prod variable substitution. Name them per environment and point
-- ${var.salesforce_connection} at the right one in each target:
--
--   salesforce_dev  /  salesforce_test  /  salesforce_prod
--
-- The bundle then references the name only -- never the credentials.
-- =============================================================================

-- Teardown
-- DROP CONNECTION IF EXISTS salesforce_prod;
-- DROP CONNECTION IF EXISTS sqlserver_prod;

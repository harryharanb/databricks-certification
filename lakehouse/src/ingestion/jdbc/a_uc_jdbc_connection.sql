-- =============================================================================
-- APPROACH 2 of 3 — Unity Catalog JDBC connection
--
-- For databases WITHOUT a bundled connector. A JDBC connection is "a securable
-- object in Unity Catalog that specifies the JDBC driver, the URL path, and
-- credentials for accessing an external database" -- governed access that
-- HIDES CONNECTION CREDENTIALS FROM QUERYING USERS.
--
-- !! THIS IS THE ONLY WAY TO REACH AN ARBITRARY DATABASE FROM SERVERLESS !!
--
-- The serverless limitation "you must use Unity Catalog to connect to external
-- data sources" means credentials and driver must be UC-GOVERNED. It does NOT
-- mean JDBC is unavailable. What is actually blocked on serverless is passing
-- url/user/password inline as Spark options (see d_raw_jdbc_classic.py).
--
-- Supported compute:
--   serverless                                  yes
--   standard / dedicated clusters               DBR 17.3 LTS+
--   SQL warehouses (Pro or serverless)          version 2025.35+
-- =============================================================================

-- -----------------------------------------------------------------------------
-- Prerequisites
--   1. Upload the JDBC driver JAR to a Unity Catalog VOLUME first.
--      The driver is read and installed from that volume into an isolated
--      sandbox at query time -- which is what keeps Spark secure and the
--      access governed.
--   2. CREATE CONNECTION privilege on the metastore.
--   3. Querying users need READ VOLUME on the volume holding the driver.
-- -----------------------------------------------------------------------------

-- =============================================================================
-- 1. Static credentials
-- =============================================================================
CREATE CONNECTION IF NOT EXISTS pg_analytics
TYPE JDBC
ENVIRONMENT (
  java_dependencies '["/Volumes/lakehouse_dev/bronze/drivers/postgresql-42.7.3.jar"]'
)
OPTIONS (
  url      'jdbc:postgresql://analytics.internal.example.com:5432/reporting',
  user     secret('lakehouse_scope', 'pg_user'),
  password secret('lakehouse_scope', 'pg_password'),

  -- externalOptionsAllowList controls which Spark options a CALLER may pass at
  -- query time. Anything not listed here is rejected -- which is how you keep
  -- someone from redirecting the connection or over-parallelising your source
  -- database. Note the URL/host itself can NEVER be overridden at query time.
  externalOptionsAllowList 'dbtable,query,partitionColumn,lowerBound,upperBound,numPartitions,fetchSize'
)
COMMENT 'Reporting Postgres — governed JDBC access, works on serverless';

-- =============================================================================
-- 2. OAuth machine-to-machine (preferred where the source supports it)
--
-- No long-lived password to rotate.
-- =============================================================================
-- CREATE CONNECTION IF NOT EXISTS warehouse_oauth
-- TYPE JDBC
-- ENVIRONMENT (
--   java_dependencies '["/Volumes/lakehouse_dev/bronze/drivers/driver.jar"]'
-- )
-- OPTIONS (
--   url            'jdbc:...',
--   client_id      secret('lakehouse_scope', 'oauth_client_id'),
--   client_secret  secret('lakehouse_scope', 'oauth_client_secret'),
--   oauth_scope    'read',
--   token_endpoint 'https://idp.example.com/oauth2/token'
-- );

-- =============================================================================
-- 3. Query it from SQL — remote_query()
--
-- The SQL equivalent of .option("databricks.connection", ...) in PySpark.
-- READ-ONLY: remote_query() does not support writes.
-- =============================================================================
SELECT *
FROM remote_query(
  'pg_analytics',
  query => 'SELECT customer_id, lifetime_value FROM analytics.customer_summary LIMIT 100'
);

-- Push the filter DOWN to the source so less data crosses the wire.
SELECT *
FROM remote_query(
  'pg_analytics',
  query => '
    SELECT region, count(*) AS n, sum(lifetime_value) AS total
    FROM analytics.customer_summary
    WHERE created_at >= ''2026-01-01''
    GROUP BY region
  '
);

-- =============================================================================
-- 4. Land it in bronze
-- =============================================================================
CREATE OR REPLACE TABLE lakehouse_dev.bronze.customer_summary_jdbc AS
SELECT *, current_timestamp() AS _ingested_at
FROM remote_query(
  'pg_analytics',
  query => 'SELECT customer_id, region, lifetime_value FROM analytics.customer_summary'
);

-- =============================================================================
-- 5. Grants
-- =============================================================================
-- GRANT USE CONNECTION ON CONNECTION pg_analytics TO `data-engineering`;
-- SHOW GRANTS ON CONNECTION pg_analytics;

-- =============================================================================
-- Limitations worth knowing
--   * 400 MiB memory limit for the JDBC driver
--   * no arbitrary DML -- no UPDATE, no DELETE
--   * writes append or overwrite WHOLE TABLES only, and only via the Spark
--     Data Source API (remote_query is read-only)
--   * URL/host cannot be overridden at query time
--   * SSL certificates unsupported
--   * incompatible with foreign catalogs
--   * the target database and the Databricks workspace CANNOT share a VPC
--
-- And a distinction worth keeping straight: a UC JDBC connection is NOT
-- Lakehouse Federation. Different mechanisms -- foreign catalogs are
-- explicitly incompatible with UC JDBC connections.
-- =============================================================================

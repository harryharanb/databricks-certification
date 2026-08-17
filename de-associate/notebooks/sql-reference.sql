-- Databricks notebook source
-- MAGIC %md
-- MAGIC # SQL Reference — Databricks DE Associate
-- MAGIC
-- MAGIC Every SQL statement the exam touches, with a comment on each explaining what it does.
-- MAGIC **Runnable top to bottom** — section 0 creates its own data.
-- MAGIC
-- MAGIC | § | Topic | § | Topic |
-- MAGIC |---|---|---|---|
-- MAGIC | 0 | Setup & sample data | 10 | Views & dynamic views |
-- MAGIC | 1 | Catalog / schema / volume DDL | 11 | Queries: joins, windows, CTEs |
-- MAGIC | 2 | Table DDL | 12 | Complex types: arrays, JSON, structs |
-- MAGIC | 3 | `ALTER TABLE` | 13 | Governance: `GRANT` / `REVOKE` / `DENY` |
-- MAGIC | 4 | Constraints | 14 | Row filters & column masks |
-- MAGIC | 5 | `DESCRIBE` & `SHOW` | 15 | Tags & comments |
-- MAGIC | 6 | DML & `MERGE` | 16 | Delta operations |
-- MAGIC | 7 | `COPY INTO` | 17 | ⚠️ Expectations — REFERENCE ONLY |
-- MAGIC | 8 | `read_files` & streaming tables | 18 | Cleanup |
-- MAGIC | 9 | Materialized views | | |
-- MAGIC
-- MAGIC ⚠️ **Not tested against a live workspace.** Expect small fixes on first run.
-- MAGIC
-- MAGIC **Before running:** replace `main` and `sql_ref` below if you use different names.
-- MAGIC Run [`pyspark-reference.py`](pyspark-reference.py) §0 first if you want the sample files.

-- COMMAND ----------

-- MAGIC %md ## 0 — Setup & sample data

-- COMMAND ----------

-- Create the schema this notebook works in. IF NOT EXISTS makes it re-runnable.
CREATE SCHEMA IF NOT EXISTS main.sql_ref
  COMMENT 'Scratch schema for the SQL reference notebook';

-- USE sets the default catalog and schema so later statements can omit them.
USE CATALOG main;
USE SCHEMA sql_ref;

-- COMMAND ----------

-- A VOLUME holds NON-TABULAR data (files) under Unity Catalog governance.
CREATE VOLUME IF NOT EXISTS main.sql_ref.files
  COMMENT 'Landing area for COPY INTO and read_files demos';

-- COMMAND ----------

-- Seed a table with literal values so every later statement has data to work on.
CREATE OR REPLACE TABLE orders (
  order_id    BIGINT,
  customer_id STRING,
  email       STRING,
  amount      DECIMAL(12,2),
  region      STRING,
  tags        ARRAY<STRING>,
  address     STRUCT<city: STRING, zip: STRING>,
  payload     STRING,
  order_date  DATE
);

INSERT INTO orders VALUES
  (1, 'C001', 'a@x.com',  250.00, 'US',   array('priority','gift'), struct('Boston','02108'), '{"channel":"web","utm":{"src":"ads"}}', DATE'2026-01-05'),
  (2, 'C002', NULL,       125.50, 'EU',   array('standard'),        struct('Berlin','10115'), '{"channel":"app"}',                     DATE'2026-01-05'),
  (3, 'C001', 'a@x.com',  940.25, 'US',   array(),                  struct('Boston','02108'), '{"channel":"web"}',                     DATE'2026-01-06'),
  (4, 'C003', 'c@x.com',  310.00, 'APAC', array('priority'),        struct('Tokyo','100-0001'),'{"channel":"store"}',                  DATE'2026-01-07'),
  (5, 'C002', 'b@x.com',   75.00, 'EU',   NULL,                     struct('Paris','75001'),  '{"channel":"app","utm":{"src":"mail"}}', DATE'2026-01-08');

CREATE OR REPLACE TABLE customers (
  customer_id STRING,
  name        STRING,
  home_region STRING
);

INSERT INTO customers VALUES
  ('C001','Acme','US'), ('C002','Beta','EU'), ('C099','Ghost','APAC');

SELECT * FROM orders;

-- COMMAND ----------

-- MAGIC %md ## 1 — Catalog / schema / volume DDL
-- MAGIC → [`../07-governance/`](../07-governance/)

-- COMMAND ----------

-- Creating a catalog needs CREATE CATALOG on the metastore — most users lack it.
-- CREATE CATALOG IF NOT EXISTS my_catalog COMMENT 'description';
-- CREATE CATALOG IF NOT EXISTS my_catalog MANAGED LOCATION 's3://bucket/path';

-- Schemas can also declare their own managed storage location.
-- CREATE SCHEMA IF NOT EXISTS c.s MANAGED LOCATION 's3://bucket/path';

-- List what exists.
SHOW CATALOGS;

-- COMMAND ----------

SHOW SCHEMAS IN main;
SHOW TABLES IN main.sql_ref;
SHOW VOLUMES IN main.sql_ref;

-- COMMAND ----------

-- Inspect containers.
DESCRIBE CATALOG main;
DESCRIBE SCHEMA EXTENDED main.sql_ref;
DESCRIBE VOLUME main.sql_ref.files;

-- COMMAND ----------

-- MAGIC %md ## 2 — Table DDL
-- MAGIC → [`../07-governance/01-managed-vs-external.md`](../07-governance/01-managed-vs-external.md)

-- COMMAND ----------

-- MANAGED table: NO LOCATION clause. Unity Catalog owns both governance AND the
-- data files, so DROP deletes the data (after a ~7-day recovery period).
CREATE TABLE IF NOT EXISTS orders_managed (
  order_id BIGINT   COMMENT 'Source system order identifier',
  amount   DECIMAL(12,2) COMMENT 'Net of discounts, excludes tax',
  region   STRING
)
COMMENT 'One row per order. Grain: order_id.'
TBLPROPERTIES ('quality' = 'silver', 'delta.enableChangeDataFeed' = 'true');

-- COMMAND ----------

-- EXTERNAL table: the LOCATION clause is what makes it external. Unity Catalog
-- owns governance ONLY — DROP removes the metadata and LEAVES the files.
-- Requires CREATE EXTERNAL TABLE on the external location.
-- CREATE TABLE orders_external (order_id BIGINT, amount DECIMAL(12,2))
-- LOCATION 's3://my-bucket/orders/';

-- COMMAND ----------

-- CTAS — create from a query. Schema is inferred from the SELECT.
CREATE OR REPLACE TABLE orders_us AS
SELECT order_id, customer_id, amount, order_date
FROM orders
WHERE region = 'US';

-- Copy a schema without the data.
CREATE TABLE IF NOT EXISTS orders_empty LIKE orders;

-- COMMAND ----------

-- Liquid clustering — the recommended layout for NEW tables. Keys can be changed
-- later WITHOUT rewriting the data, unlike partition keys. Max 4 keys.
CREATE OR REPLACE TABLE orders_clustered
CLUSTER BY (order_date, region)
AS SELECT * FROM orders;

-- CLUSTER BY AUTO lets predictive optimization pick and adapt the keys
-- from observed query patterns (DBR 15.4 LTS+).
-- CREATE TABLE t CLUSTER BY AUTO AS SELECT ...;

-- Legacy: physical partitioning. Partition on LOW-cardinality columns only —
-- never on IDs or timestamps, which explode the file count.
-- CREATE TABLE t PARTITIONED BY (order_date) AS SELECT ...;

-- COMMAND ----------

-- MAGIC %md ## 3 — `ALTER TABLE`

-- COMMAND ----------

-- Add, rename and drop columns.
ALTER TABLE orders_managed ADD COLUMN customer_id STRING COMMENT 'FK to customers';
ALTER TABLE orders_managed RENAME COLUMN customer_id TO cust_id;
ALTER TABLE orders_managed DROP COLUMN cust_id;

-- Add several at once, with position control.
ALTER TABLE orders_managed ADD COLUMNS (
  channel STRING COMMENT 'web | app | store',
  updated_at TIMESTAMP
);

-- COMMAND ----------

-- Column-level changes.
ALTER TABLE orders_managed ALTER COLUMN amount COMMENT 'Net of discounts';
ALTER TABLE orders_managed ALTER COLUMN region SET NOT NULL;   -- verifies existing rows first
ALTER TABLE orders_managed ALTER COLUMN region DROP NOT NULL;

-- COMMAND ----------

-- Table-level changes.
ALTER TABLE orders_managed SET TBLPROPERTIES ('owner_team' = 'data-eng');
ALTER TABLE orders_managed UNSET TBLPROPERTIES ('owner_team');

-- Change the layout of an existing table.
ALTER TABLE orders_clustered CLUSTER BY (region);

-- Rename the table. This updates ONLY the metastore reference — no data moves,
-- no transaction log entry. It also breaks every reference to the old name.
-- ALTER TABLE orders_empty RENAME TO orders_empty_v2;

-- Change ownership. Prefer assigning ownership to a GROUP, not a person.
-- ALTER TABLE orders_managed OWNER TO `data-engineering`;

-- COMMAND ----------

-- Convert an EXTERNAL table to MANAGED (Delta format, DBR 17.3 LTS+).
-- Preserves name, settings, permissions, views and history. Data is retained in
-- the external location for 14 days so it can be rolled back.
-- ALTER TABLE orders_external SET MANAGED;
-- ALTER TABLE orders_external UNSET MANAGED;    -- roll back within 14 days

-- COMMAND ----------

-- MAGIC %md ## 4 — Constraints
-- MAGIC → [`../03-transformation/08-data-quality.md`](../03-transformation/08-data-quality.md)

-- COMMAND ----------

-- ENFORCED constraints — these actually block bad data.

-- CHECK: a boolean expression that must be true for every row.
ALTER TABLE orders ADD CONSTRAINT valid_amount CHECK (amount >= 0);
ALTER TABLE orders ADD CONSTRAINT valid_region CHECK (region IN ('US','EU','APAC'));

-- CHECK allows only DETERMINISTIC functions.
-- NOT allowed: user-defined functions, aggregates, window functions,
-- or functions returning multiple rows.

-- NOT NULL: the system verifies existing rows comply before applying it.
ALTER TABLE orders ALTER COLUMN order_id SET NOT NULL;

-- Drop a constraint by name.
-- ALTER TABLE orders DROP CONSTRAINT valid_region;

-- COMMAND ----------

-- INFORMATIONAL ONLY — these are NOT ENFORCED. They exist for documentation
-- and query optimization. Nothing stops duplicate or orphaned rows.
-- Requires Unity Catalog + Delta, DBR 13.3 LTS+.
ALTER TABLE customers ALTER COLUMN customer_id SET NOT NULL;
ALTER TABLE customers ADD CONSTRAINT pk_customer PRIMARY KEY (customer_id);

-- FOREIGN KEY must reference a primary key or unique constraint.
-- Also NOT enforced — orphans are still possible, which is why referential
-- integrity needs a data-quality check rather than a constraint.
-- ALTER TABLE orders ADD CONSTRAINT fk_customer
--   FOREIGN KEY (customer_id) REFERENCES customers(customer_id);

-- COMMAND ----------

-- MAGIC %md ## 5 — `DESCRIBE` & `SHOW`

-- COMMAND ----------

-- Columns and types.
DESCRIBE TABLE orders;

-- Adds partitioning, properties, location, owner and provider.
DESCRIBE TABLE EXTENDED orders;

-- Delta-specific physical detail: numFiles, sizeInBytes, clustering columns.
DESCRIBE DETAIL orders;

-- COMMAND ----------

-- Every version of the table: operation, user, timestamp, and operation metrics.
-- The starting point for "what changed and when", and for time travel.
DESCRIBE HISTORY orders;

-- COMMAND ----------

-- Describe a query's output schema without running it.
DESCRIBE QUERY SELECT region, sum(amount) FROM orders GROUP BY region;

-- Describe a function's signature.
DESCRIBE FUNCTION EXTENDED approx_count_distinct;

-- COMMAND ----------

-- SHOW variants.
SHOW TABLES IN main.sql_ref;
SHOW TABLES IN main.sql_ref LIKE 'orders*';
SHOW COLUMNS IN orders;
SHOW CREATE TABLE orders;              -- the DDL that would recreate it
SHOW TBLPROPERTIES orders;
SHOW VIEWS IN main.sql_ref;
SHOW FUNCTIONS LIKE 'approx*';
-- SHOW PARTITIONS t;                  -- partitioned tables only

-- COMMAND ----------

-- MAGIC %md ## 6 — DML & `MERGE`

-- COMMAND ----------

-- INSERT INTO appends rows.
INSERT INTO orders_us VALUES (6, 'C004', 55.00, DATE'2026-01-09');

-- INSERT ... BY NAME matches columns by NAME rather than position —
-- safer when column order differs.
INSERT INTO orders_us BY NAME
SELECT 7 AS order_id, DATE'2026-01-10' AS order_date, 'C005' AS customer_id, 88.00 AS amount;

-- INSERT OVERWRITE replaces ALL rows (or matching partitions).
-- INSERT OVERWRITE orders_us SELECT * FROM orders WHERE region = 'US';

-- COMMAND ----------

-- UPDATE and DELETE. With deletion vectors enabled these mark rows in metadata
-- rather than rewriting whole Parquet files.
UPDATE orders SET region = 'USA' WHERE region = 'US';
UPDATE orders SET region = 'US'  WHERE region = 'USA';   -- put it back

DELETE FROM orders WHERE amount < 0;    -- no rows match; shown for the syntax

-- TRUNCATE removes all rows but keeps the table and schema.
-- TRUNCATE TABLE orders_empty;

-- COMMAND ----------

-- MERGE — the upsert. Idempotent, so safe to re-run, which is what makes it the
-- right write pattern for jobs that might be retried or repaired.
CREATE OR REPLACE TEMP VIEW order_updates AS
SELECT * FROM VALUES
  (1, 'C001', 999.00, DATE'2026-01-05'),
  (99, 'C009',  42.00, DATE'2026-01-11')
AS t(order_id, customer_id, amount, order_date);

MERGE INTO orders_us AS target
USING order_updates AS source
  ON target.order_id = source.order_id

-- Update rows that match, optionally with an extra condition.
WHEN MATCHED AND source.amount > 0 THEN
  UPDATE SET target.amount = source.amount, target.order_date = source.order_date

-- Delete matched rows meeting a condition.
WHEN MATCHED AND source.amount < 0 THEN
  DELETE

-- Insert rows present in the source but not the target.
WHEN NOT MATCHED THEN
  INSERT (order_id, customer_id, amount, order_date)
  VALUES (source.order_id, source.customer_id, source.amount, source.order_date)

-- Act on target rows with NO matching source row — useful for full-snapshot syncs.
WHEN NOT MATCHED BY SOURCE AND target.order_date < DATE'2020-01-01' THEN
  DELETE;

SELECT * FROM orders_us ORDER BY order_id;

-- COMMAND ----------

-- Shorthand when the schemas match exactly.
-- MERGE INTO target USING source ON target.id = source.id
-- WHEN MATCHED THEN UPDATE SET *
-- WHEN NOT MATCHED THEN INSERT *;

-- COMMAND ----------

-- MAGIC %md ## 7 — `COPY INTO`
-- MAGIC → [`../02-ingestion/05-copy-into.md`](../02-ingestion/05-copy-into.md)

-- COMMAND ----------

-- COPY INTO loads files from cloud storage into a Delta table with EXACTLY-ONCE
-- (idempotent) file processing BY DEFAULT — already-loaded files are skipped on
-- re-runs. That is what makes it safe to schedule repeatedly.
--
-- FORMAT_OPTIONS controls how files are PARSED.
-- COPY_OPTIONS   controls how the COPY BEHAVES.
-- Note mergeSchema appears in both and means slightly different things.

CREATE TABLE IF NOT EXISTS orders_copy (
  order_id BIGINT, customer STRING, amount DOUBLE, region STRING, order_date STRING
);

-- Requires files at the path. Run pyspark-reference.py §0 first to create them.
-- COPY INTO orders_copy
-- FROM '/Volumes/main/sql_ref/files/csv'
-- FILEFORMAT = CSV
-- FORMAT_OPTIONS (
--   'header'      = 'true',
--   'inferSchema' = 'true',
--   'mergeSchema' = 'true',       -- infer and evolve while parsing
--   'multiLine'   = 'false'       -- 'true' for multi-line JSON objects
-- )
-- COPY_OPTIONS (
--   'mergeSchema' = 'true'        -- let a schemaless target acquire columns
--   -- , 'force' = 'true'         -- !! OVERRIDES IDEMPOTENCY, reloads everything !!
-- );

-- Load a subset of files.
-- COPY INTO t FROM '/path' FILEFORMAT = JSON FILES = ('a.json','b.json');
-- COPY INTO t FROM '/path' FILEFORMAT = JSON PATTERN = '*2026*.json';

-- Transform on the way in with a subquery.
-- COPY INTO orders_copy FROM (
--   SELECT CAST(order_id AS BIGINT), upper(region) AS region FROM '/path'
-- ) FILEFORMAT = CSV FORMAT_OPTIONS ('header' = 'true');

-- COMMAND ----------

-- MAGIC %md ## 8 — `read_files` & streaming tables
-- MAGIC → [`../02-ingestion/06-streaming-tables.md`](../02-ingestion/06-streaming-tables.md)

-- COMMAND ----------

-- read_files is a table-valued function that reads files into tabular form.
-- Options MUST use named-parameter syntax (=>), not positional.
--
-- WATCH THE DEFAULT: read_files defaults inferColumnTypes to TRUE, whereas
-- Auto Loader's cloudFiles.inferColumnTypes defaults to FALSE.

-- SELECT * FROM read_files(
--   '/Volumes/main/sql_ref/files/json',
--   format             => 'json',
--   inferColumnTypes   => true,
--   schemaEvolutionMode => 'addNewColumns',
--   schemaHints        => 'amount DOUBLE, order_date DATE',
--   maxFilesPerTrigger => 1000,
--   includeExistingFiles => true
-- ) LIMIT 20;

-- The _metadata column must be selected EXPLICITLY.
-- SELECT order_id, _metadata.file_path, _metadata.file_size
-- FROM read_files('/Volumes/main/sql_ref/files/json', format => 'json');

-- COMMAND ----------

-- A STREAMING TABLE ingests incrementally. The STREAM keyword is MANDATORY.
-- Using STREAM read_files() leverages Auto Loader underneath — this is how you
-- get Auto Loader from pure SQL, and it is Databricks' recommendation for SQL
-- users over COPY INTO.
--
-- A pipeline is created automatically for each streaming table. It runs on
-- SERVERLESS and does NOT consume SQL warehouse compute.

-- CREATE OR REFRESH STREAMING TABLE orders_streaming
--   SCHEDULE EVERY 1 hour
--   COMMENT 'Bronze orders, incremental append-only'
--   TBLPROPERTIES ('quality' = 'bronze')
-- AS SELECT *, _metadata.file_path AS _source_file, current_timestamp() AS _ingested_at
--    FROM STREAM read_files(
--      '/Volumes/main/sql_ref/files/json',
--      format => 'json',
--      inferColumnTypes => true
--      -- includeExistingFiles => false   -- only NEWLY arrived files
--    );

-- Incremental refresh — evaluates only new rows and APPENDS them.
-- REFRESH STREAMING TABLE orders_streaming;

-- FULL refresh — recomputes from ALL source data. Needed after you change the
-- table definition, because a normal refresh does NOT reprocess history.
-- REFRESH STREAMING TABLE orders_streaming FULL;

-- COMMAND ----------

-- MAGIC %md ## 9 — Materialized views
-- MAGIC → [`../03-transformation/07-gold-layer-objects.md`](../03-transformation/07-gold-layer-objects.md)

-- COMMAND ----------

-- A materialized view PHYSICALLY STORES query results and refreshes them,
-- unlike a standard view which recomputes on every query.
-- Refreshes create a serverless pipeline, billed as serverless Lakeflow
-- pipelines DBUs, INDEPENDENT of the SQL warehouse. Cost scales with data
-- volume, not warehouse size.
CREATE OR REPLACE MATERIALIZED VIEW daily_revenue AS
SELECT order_date, region, sum(amount) AS total, count(*) AS n_orders
FROM orders
GROUP BY order_date, region;

-- COMMAND ----------

-- Auto-refresh when source data changes.
-- CREATE OR REPLACE MATERIALIZED VIEW mv_trigger
-- TRIGGER ON UPDATE
-- AS SELECT region, sum(amount) FROM orders GROUP BY region;

-- Refresh on a cron schedule.
-- CREATE OR REPLACE MATERIALIZED VIEW mv_scheduled
-- SCHEDULE CRON '0 30 3 * * ?' AT TIME ZONE 'UTC'
-- AS SELECT region, sum(amount) FROM orders GROUP BY region;

-- Manual refresh. Synchronous by default; ASYNC returns immediately.
REFRESH MATERIALIZED VIEW daily_revenue;
-- REFRESH MATERIALIZED VIEW daily_revenue ASYNC;

SELECT * FROM daily_revenue ORDER BY order_date;

-- COMMAND ----------

-- MAGIC %md ## 10 — Views & dynamic views
-- MAGIC → [`../07-governance/06-row-column-security.md`](../07-governance/06-row-column-security.md)

-- COMMAND ----------

-- A view is a SAVED QUERY — no storage, always current, recomputed every time.
-- Creating one requires USE CATALOG, USE SCHEMA and CREATE TABLE on the schema
-- (there is no separate CREATE VIEW privilege).
CREATE OR REPLACE VIEW orders_summary AS
SELECT region, count(*) AS n_orders, sum(amount) AS total
FROM orders
GROUP BY region;

SELECT * FROM orders_summary;

-- COMMAND ----------

-- Session-scoped temporary view. Global temp views are NOT supported on serverless.
CREATE OR REPLACE TEMP VIEW recent_orders AS
SELECT * FROM orders WHERE order_date >= DATE'2026-01-06';

SELECT * FROM recent_orders;

-- COMMAND ----------

-- DYNAMIC VIEW — different users see different data, decided at query time.
--
-- is_account_group_member() checks ACCOUNT-level groups — use this.
-- is_member() checks WORKSPACE-LOCAL groups and exists only for legacy
-- compatibility.
CREATE OR REPLACE VIEW orders_redacted AS
SELECT
  order_id,
  customer_id,
  -- Column-level: show the real value only to the group.
  CASE WHEN is_account_group_member('auditors') THEN email ELSE 'REDACTED' END AS email,
  amount,
  region
FROM orders
-- Row-level: restrict which rows are visible.
WHERE is_account_group_member('managers') OR amount <= 1000;

SELECT * FROM orders_redacted;

-- Other identity functions: current_user(), session_user() (returns the email).
SELECT current_user() AS me, session_user() AS session_email;

-- WARNING: do not also grant direct access to the base table, or users simply
-- bypass the view.

-- COMMAND ----------

-- MAGIC %md ## 11 — Queries: joins, windows, CTEs
-- MAGIC → [`../03-transformation/03-joins-unions.md`](../03-transformation/03-joins-unions.md)

-- COMMAND ----------

-- All join types.
SELECT o.order_id, c.name FROM orders o INNER JOIN customers c ON o.customer_id = c.customer_id;
SELECT o.order_id, c.name FROM orders o LEFT  JOIN customers c ON o.customer_id = c.customer_id;
SELECT o.order_id, c.name FROM orders o RIGHT JOIN customers c ON o.customer_id = c.customer_id;
SELECT o.order_id, c.name FROM orders o FULL  OUTER JOIN customers c ON o.customer_id = c.customer_id;

-- LEFT SEMI returns left rows that HAVE a match — left columns only, no duplication.
SELECT * FROM orders o LEFT SEMI JOIN customers c ON o.customer_id = c.customer_id;

-- LEFT ANTI returns left rows with NO match — the standard way to find orphans.
SELECT * FROM orders o LEFT ANTI JOIN customers c ON o.customer_id = c.customer_id;

-- CROSS JOIN is the Cartesian product.
-- WARNING: omitting join criteria turns ANY join into a cross join.
SELECT count(*) FROM orders CROSS JOIN customers;

-- COMMAND ----------

-- USING vs ON. USING requires the column to exist in both relations and returns
-- it ONCE; ON accepts any expression and keeps both copies.
SELECT * FROM orders JOIN customers USING (customer_id);

-- A broadcast hint forces the small side to every executor, avoiding a shuffle
-- of the large side.
SELECT /*+ BROADCAST(c) */ o.order_id, c.name
FROM orders o JOIN customers c ON o.customer_id = c.customer_id;

-- COMMAND ----------

-- Set operations.
-- UNION removes duplicates; UNION ALL keeps them.
-- (In PySpark, union() keeps duplicates — it behaves like SQL's UNION ALL.)
SELECT region FROM orders
UNION
SELECT home_region FROM customers;

SELECT region FROM orders
UNION ALL
SELECT home_region FROM customers;

SELECT region FROM orders INTERSECT SELECT home_region FROM customers;
SELECT region FROM orders EXCEPT    SELECT home_region FROM customers;

-- COMMAND ----------

-- Aggregations with a post-aggregation filter.
SELECT
  region,
  count(*)                        AS n_rows,            -- counts NULLs too
  count(email)                    AS n_with_email,      -- non-null only
  count(DISTINCT customer_id)     AS exact_customers,   -- exact, needs a shuffle
  approx_count_distinct(customer_id) AS approx_customers, -- HyperLogLog, ~5% rsd
  sum(amount)                     AS total,
  avg(amount)                     AS mean_amount,       -- ignores NULLs
  min(amount) AS min_amount, max(amount) AS max_amount,
  collect_list(customer_id)       AS all_customers,     -- keeps duplicates
  collect_set(customer_id)        AS unique_customers   -- deduplicated
FROM orders
GROUP BY region
HAVING sum(amount) > 100                                -- filters AFTER grouping
ORDER BY total DESC;

-- COMMAND ----------

-- Window functions. QUALIFY filters on a window result without a subquery.
SELECT
  order_id, region, amount,
  row_number() OVER (PARTITION BY region ORDER BY amount DESC) AS rn,       -- unique
  rank()       OVER (PARTITION BY region ORDER BY amount DESC) AS rnk,      -- ties skip
  dense_rank() OVER (PARTITION BY region ORDER BY amount DESC) AS dense,    -- ties no skip
  lag(amount)  OVER (PARTITION BY region ORDER BY order_date) AS prev_amount,
  lead(amount) OVER (PARTITION BY region ORDER BY order_date) AS next_amount,
  sum(amount)  OVER (PARTITION BY region ORDER BY order_date
                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total
FROM orders
QUALIFY rn <= 2;

-- COMMAND ----------

-- The deduplication pattern: keep exactly one row per key, deterministically.
SELECT * EXCEPT (rn) FROM (
  SELECT *, row_number() OVER (PARTITION BY customer_id ORDER BY order_date DESC) AS rn
  FROM orders
) WHERE rn = 1;

-- SELECT * EXCEPT (...) is also the SQL way to drop columns from a result.

-- COMMAND ----------

-- CTEs make multi-step logic readable.
WITH regional AS (
  SELECT region, sum(amount) AS total FROM orders GROUP BY region
),
ranked AS (
  SELECT *, rank() OVER (ORDER BY total DESC) AS r FROM regional
)
SELECT * FROM ranked WHERE r <= 2;

-- COMMAND ----------

-- PIVOT turns row values into columns.
SELECT * FROM (SELECT region, amount, order_date FROM orders)
PIVOT (sum(amount) FOR region IN ('US', 'EU', 'APAC'));

-- ROLLUP adds subtotals and a grand total; CUBE adds every combination;
-- GROUPING SETS lets you list exactly which groupings you want.
SELECT region, order_date, sum(amount) FROM orders GROUP BY ROLLUP (region, order_date);
SELECT region, order_date, sum(amount) FROM orders GROUP BY CUBE (region, order_date);
SELECT region, order_date, sum(amount) FROM orders
GROUP BY GROUPING SETS ((region), (order_date), ());

-- COMMAND ----------

-- Conditionals and null handling.
SELECT
  order_id,
  CASE WHEN amount < 100 THEN 'small'
       WHEN amount < 500 THEN 'medium'
       ELSE 'large' END           AS size_band,
  coalesce(email, 'no-email')     AS email,     -- first non-null argument
  nvl(email, 'no-email')          AS email_nvl,
  nullif(region, 'US')            AS null_if_us,
  greatest(amount, 500)           AS at_least_500,   -- across COLUMNS
  least(amount, 500)              AS capped_500
FROM orders;

-- COMMAND ----------

-- MAGIC %md ## 12 — Complex types: arrays, JSON, structs
-- MAGIC → [`../03-transformation/04-columns-rows-arrays.md`](../03-transformation/04-columns-rows-arrays.md)

-- COMMAND ----------

-- explode produces one row per array element.
-- CRITICAL: explode emits NO ROWS for a NULL or empty array — the row disappears.
SELECT order_id, tag FROM orders, LATERAL explode(tags) AS t(tag);

-- explode_outer keeps the row with a NULL element.
SELECT order_id, tag FROM orders, LATERAL explode_outer(tags) AS t(tag);

-- posexplode also returns the position.
SELECT order_id, pos, tag FROM orders, LATERAL posexplode(tags) AS t(pos, tag);

-- Legacy syntax, still seen in older material (pre-DBR 12.2).
SELECT order_id, tag FROM orders LATERAL VIEW explode(tags) t AS tag;
SELECT order_id, tag FROM orders LATERAL VIEW OUTER explode(tags) t AS tag;

-- COMMAND ----------

-- Array functions. Subscript [...] is 0-BASED; element_at() is 1-BASED.
SELECT
  order_id,
  tags,
  size(tags)                     AS n_tags,        -- -1 for NULL, 0 for empty
  array_contains(tags, 'gift')   AS has_gift,
  sort_array(tags)               AS sorted,
  array_distinct(tags)           AS deduped,
  tags[0]                        AS first_0based,
  element_at(tags, 1)            AS first_1based,
  concat_ws(',', tags)           AS as_csv,
  slice(tags, 1, 1)              AS first_element_array
FROM orders;

-- COMMAND ----------

-- Higher-order functions process arrays WITHOUT exploding them,
-- so you keep one row per record.
SELECT
  order_id,
  transform(tags, t -> upper(t))            AS uppercased,
  filter(tags, t -> t != 'gift')            AS without_gift,
  exists(tags, t -> t = 'priority')         AS is_priority,
  aggregate(array(1,2,3), 0, (acc, x) -> acc + x) AS summed
FROM orders;

-- COMMAND ----------

-- Structs: dot notation, and .* to flatten every field.
SELECT order_id, address.city, address.zip FROM orders;
SELECT order_id, address.* FROM orders;

-- Build a struct.
SELECT order_id, struct(region, amount) AS info FROM orders;

-- COMMAND ----------

-- JSON stored as a STRING column: navigate with the : operator.
-- The : operator ALWAYS returns STRING unless you cast.
SELECT
  order_id,
  payload:channel                     AS channel,          -- dot: case-INsensitive
  payload:utm.src                     AS utm_source,       -- nested
  payload:['channel']                 AS bracket_form,     -- bracket: case-SENSITIVE
  payload:channel::string             AS cast_simple,      -- :: casts simple types
  from_json(payload, 'channel STRING, utm STRUCT<src: STRING>') AS parsed
                                                           -- from_json for complex
FROM orders;

-- Extract without full parsing.
SELECT order_id, get_json_object(payload, '$.utm.src') AS src FROM orders;

-- COMMAND ----------

-- VARIANT (DBR 15.3+) is the recommended type for most semi-structured JSON —
-- better read and write performance than a JSON string.
SELECT parse_json(payload) AS v FROM orders LIMIT 2;

-- NOTE: statistics, partitioning and clustering do NOT reach inside JSON strings
-- or maps. Promote frequently filtered fields into real columns.

-- COMMAND ----------

-- MAGIC %md ## 13 — Governance: `GRANT` / `REVOKE` / `DENY`
-- MAGIC → [`../07-governance/05-grant-revoke-deny.md`](../07-governance/05-grant-revoke-deny.md)

-- COMMAND ----------

-- Privileges are granted to USERS (by email), GROUPS (by name) or SERVICE
-- PRINCIPALS (by applicationId). Use backticks for special characters.
--
-- Best practice: grant to GROUPS, not individual users.
--
-- These are commented out because they need principals that actually exist.
-- Replace the principal and uncomment to run.

-- THE THREE-LEVEL CHAIN. A user granted only SELECT still gets "permission
-- denied" — USE CATALOG and USE SCHEMA are prerequisites for everything.
-- GRANT USE CATALOG ON CATALOG main            TO `data-engineers`;
-- GRANT USE SCHEMA  ON SCHEMA  main.sql_ref    TO `data-engineers`;
-- GRANT SELECT      ON TABLE   main.sql_ref.orders TO `data-engineers`;

-- COMMAND ----------

-- Data privileges.
-- GRANT SELECT ON TABLE orders TO `analysts`;            -- read
-- GRANT MODIFY ON TABLE orders TO `etl-sp`;              -- insert/update/delete
-- GRANT READ VOLUME  ON VOLUME main.sql_ref.files TO `analysts`;   -- NOT "SELECT"
-- GRANT WRITE VOLUME ON VOLUME main.sql_ref.files TO `etl-sp`;

-- Creation privileges. Note creating a VIEW requires CREATE TABLE —
-- there is no CREATE VIEW privilege.
-- GRANT CREATE TABLE  ON SCHEMA main.sql_ref TO `data-engineers`;
-- GRANT CREATE SCHEMA ON CATALOG main TO `data-engineers`;

-- Discovery WITHOUT data access, and unusually without needing USE CATALOG.
-- Databricks recommends granting this broadly.
-- GRANT BROWSE ON CATALOG main TO `account users`;

-- Other privileges.
-- GRANT EXECUTE ON FUNCTION main.sql_ref.my_udf TO `analysts`;
-- GRANT REFRESH ON MATERIALIZED VIEW daily_revenue TO `analysts`;
-- GRANT APPLY TAG ON SCHEMA main.sql_ref TO `data-stewards`;

-- ALL PRIVILEGES grants everything applicable EXCEPT MANAGE,
-- EXTERNAL USE SCHEMA and EXTERNAL USE LOCATION — a deliberate guard against
-- unintended escalation.
-- GRANT ALL PRIVILEGES ON SCHEMA main.sql_ref TO `data-engineers`;
-- GRANT MANAGE ON SCHEMA main.sql_ref TO `data-leads`;    -- must be explicit

-- COMMAND ----------

-- REVOKE removes a privilege. It SUCCEEDS even if the privilege was never
-- granted — it is idempotent, not an error.
-- REVOKE SELECT ON TABLE orders FROM `analysts`;

-- Transfer ownership. Only a metastore admin can transfer a view, function or
-- model to an arbitrary user; ordinary owners can only transfer to themselves
-- or to groups they belong to.
-- ALTER TABLE orders OWNER TO `data-engineering`;

-- Inspect current grants.
SHOW GRANTS ON TABLE orders;
-- SHOW GRANTS `analysts` ON SCHEMA main.sql_ref;

-- COMMAND ----------

-- DENY — REFERENCE ONLY.
--
-- WARNING: DENY "applies exclusively to the hive_metastore catalog and its
-- objects. It is NOT SUPPORTED BY UNITY CATALOG."
--
-- Semantics where it does apply:
--   * denial TAKES PRECEDENCE over any explicit or implicit grant
--   * it CASCADES downward (schema -> all objects; catalog -> all schemas)
--   * you UNDO it with REVOKE, not GRANT — a GRANT cannot override a DENY
--
-- DENY SELECT ON TABLE hive_metastore.default.t TO `someone@example.com`;
-- REVOKE SELECT ON TABLE hive_metastore.default.t FROM `someone@example.com`;

-- COMMAND ----------

-- MAGIC %md ## 14 — Row filters & column masks
-- MAGIC → [`../07-governance/06-row-column-security.md`](../07-governance/06-row-column-security.md)

-- COMMAND ----------

-- Both are SQL UDFs evaluated AT QUERY TIME and bound to a table by its owner.
-- Requires DBR 12.2 LTS+.
--
-- Databricks recommends SQL UDFs over Python for these, and simple expressions
-- (CASE over mapping tables, few arguments, no error-throwing expressions) so
-- the optimizer can push operations down.

-- A ROW FILTER returns BOOLEAN. Returning FALSE EXCLUDES the row.
CREATE OR REPLACE FUNCTION region_filter(region STRING)
RETURN is_account_group_member('admins') OR region = 'US';

-- Bind it to the table, naming the column(s) passed to the function.
ALTER TABLE orders SET ROW FILTER region_filter ON (region);

SELECT * FROM orders;     -- now filtered for non-admins

-- COMMAND ----------

-- A COLUMN MASK takes the column value and returns the original or a masked
-- version. One mask per column; the return type must match or be castable to
-- the column's type. It can accept MULTIPLE columns for conditional logic.
CREATE OR REPLACE FUNCTION email_mask(email STRING)
RETURN CASE
  WHEN is_account_group_member('auditors') THEN email
  ELSE regexp_replace(email, '(?<=.).*?(?=@)', '***')
END;

ALTER TABLE orders ALTER COLUMN email SET MASK email_mask;

SELECT order_id, email FROM orders;

-- COMMAND ----------

-- Remove them.
ALTER TABLE orders DROP ROW FILTER;
ALTER TABLE orders ALTER COLUMN email DROP MASK;

-- LIMITATIONS worth knowing:
--   * cannot be applied to VIEWS
--   * time travel does NOT work with row-level security
--   * incompatible with Change Data Feed
--   * deep/shallow clones unsupported on protected tables
--   * type mismatches between column and UDF parameter silently become NULL
--     when ANSI mode is off — enable spark.sql.ansi.enabled to surface them
--
-- ABAC policies are the recommended alternative: attached at catalog or schema
-- level, applied automatically via governed tags, managed centrally, and they
-- cover tables created LATER.

-- COMMAND ----------

-- MAGIC %md ## 15 — Tags & comments

-- COMMAND ----------

-- Comments make data discoverable. The most valuable one states the GRAIN.
COMMENT ON SCHEMA main.sql_ref IS 'Scratch schema for the SQL reference notebook';
COMMENT ON TABLE orders IS 'One row per order. Grain: order_id. Seeded by this notebook.';
ALTER TABLE orders ALTER COLUMN amount COMMENT 'Net of discounts, excludes tax';

-- COMMAND ----------

-- Tags are key-value metadata. They serve discovery AND enforcement —
-- governed tags are what ABAC policies key on. Requires APPLY TAG.
ALTER TABLE orders SET TAGS ('domain' = 'sales', 'tier' = 'bronze');
ALTER TABLE orders ALTER COLUMN email SET TAGS ('pii' = 'true');

-- Remove tags.
-- ALTER TABLE orders UNSET TAGS ('tier');

-- NOTE: tags do NOT survive CLONE — a cloned table loses them, and with them
-- any ABAC protection keyed on them.

-- COMMAND ----------

-- MAGIC %md ## 16 — Delta operations
-- MAGIC → [`../06-troubleshooting/`](../06-troubleshooting/)

-- COMMAND ----------

-- OPTIMIZE compacts small files. On MANAGED tables predictive optimization runs
-- this automatically, so you rarely call it by hand.
OPTIMIZE orders;

-- Full recluster — needed after changing clustering keys, since plain OPTIMIZE
-- only clusters new data.
-- OPTIMIZE orders_clustered FULL;

-- ZORDER is legacy: NOT idempotent, and it loses effectiveness with multiple
-- columns. Prefer liquid clustering.
-- OPTIMIZE orders ZORDER BY (region);

-- COMMAND ----------

-- VACUUM removes data files no longer referenced by the table and older than the
-- retention threshold. Default retention is 7 days.
-- Running VACUUM is what makes deleted data actually unrecoverable — important
-- for compliance, and dangerous for shallow clones of this table.
-- VACUUM orders;
-- VACUUM orders RETAIN 168 HOURS;
VACUUM orders DRY RUN;      -- lists what WOULD be deleted, deletes nothing

-- COMMAND ----------

-- TIME TRAVEL — query an earlier version.
SELECT * FROM orders VERSION AS OF 0;
-- SELECT * FROM orders TIMESTAMP AS OF '2026-08-01 00:00:00';
-- SELECT * FROM orders@v0;                       -- shorthand

-- RESTORE rolls the table back, writing a NEW version (nothing is lost).
-- RESTORE TABLE orders TO VERSION AS OF 0;

-- COMMAND ----------

-- CLONE.
--   DEEP    copies data AND metadata; independent of the source
--   SHALLOW copies metadata ONLY and REFERENCES the source's data files
-- Bare CLONE means DEEP — the expensive one is the default.
CREATE OR REPLACE TABLE orders_deep_clone DEEP CLONE orders;
CREATE OR REPLACE TABLE orders_shallow_clone SHALLOW CLONE orders;

-- Clone at a point in time.
-- CREATE TABLE t SHALLOW CLONE orders VERSION AS OF 0;
-- CREATE TABLE t SHALLOW CLONE orders TIMESTAMP AS OF '2026-08-01';

-- WARNING: running VACUUM on the SOURCE breaks a shallow clone with
-- FileNotFoundException. Neither clone type copies Delta history, the table
-- description, or UNITY CATALOG TAGS — so ABAC protection is lost on a clone.

-- COMMAND ----------

-- CHANGE DATA FEED — row-level changes between versions.
-- Enable with TBLPROPERTIES (set on orders_managed in §2).
-- Returns _change_type (insert / update_preimage / update_postimage / delete),
-- _commit_version and _commit_timestamp.
-- NOTE an UPDATE produces TWO rows: preimage and postimage.
-- SELECT * FROM table_changes('orders_managed', 0, 10);
-- SELECT * FROM table_changes('orders_managed', '2026-08-01 00:00:00.000', current_timestamp());

-- COMMAND ----------

-- REORG rewrites files to physically apply deletion vectors.
-- DELETE alone only marks rows; the data stays in the Parquet files until this
-- runs, and stays in cloud storage until VACUUM. All three steps are required
-- for real erasure.
-- REORG TABLE orders APPLY (PURGE);

-- COMMAND ----------

-- MAGIC %md ## 17 — ⚠️ Expectations — REFERENCE ONLY
-- MAGIC
-- MAGIC **These clauses only work inside a Lakeflow Spark Declarative Pipeline.**
-- MAGIC They are not valid in a normal SQL notebook.
-- MAGIC
-- MAGIC Working version: [`../../lakehouse/src/ingestion/autoloader/c_streaming_table.sql`](../../lakehouse/src/ingestion/autoloader/c_streaming_table.sql)

-- COMMAND ----------

-- REFERENCE ONLY — do not run.
--
-- Three actions on violation:
--   EXPECT (...)                          warn  — DEFAULT.
--                                         !! INVALID RECORDS ARE STILL WRITTEN !!
--   EXPECT (...) ON VIOLATION DROP ROW    drop  — excluded from output, count logged
--   EXPECT (...) ON VIOLATION FAIL UPDATE fail  — pipeline halts, transaction rolls back
--
-- Constraints must be valid SQL but CANNOT use custom Python functions,
-- external service calls, or subqueries.
--
-- Expectations apply ONLY to streaming tables, materialized views and
-- temporary views.
--
-- CREATE OR REFRESH STREAMING TABLE orders_validated (
--   CONSTRAINT valid_order_id EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW,
--   CONSTRAINT valid_amount   EXPECT (amount >= 0),                    -- warn only
--   CONSTRAINT valid_region   EXPECT (region IN ('US','EU','APAC')) ON VIOLATION DROP ROW,
--   CONSTRAINT has_date       EXPECT (order_date IS NOT NULL) ON VIOLATION FAIL UPDATE
-- )
-- AS SELECT * FROM STREAM read_files('/Volumes/main/sql_ref/files/json', format => 'json');

-- COMMAND ----------

-- MAGIC %md ## 18 — Cleanup

-- COMMAND ----------

-- Drop individual objects.
-- DROP VIEW IF EXISTS orders_summary;
-- DROP VIEW IF EXISTS orders_redacted;
-- DROP MATERIALIZED VIEW IF EXISTS daily_revenue;
-- DROP TABLE IF EXISTS orders_shallow_clone;
-- DROP FUNCTION IF EXISTS region_filter;

-- Or remove everything this notebook created.
-- DROP SCHEMA IF EXISTS main.sql_ref CASCADE;
--
-- REMINDER: DROP on a MANAGED table deletes the data files (after the recovery
-- period, default 7 days, configurable 7-30). DROP on an EXTERNAL table removes
-- only the metadata and leaves the files in cloud storage.

SELECT 'Done. Uncomment the DROP statements above to clean up.' AS status;

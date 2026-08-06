-- =============================================================================
-- COPY INTO — idempotent SQL file loading
--
-- "Loads data from a file location into a Delta table" with EXACTLY-ONCE
-- (idempotent) file processing BY DEFAULT: "files in the source location that
-- have already been loaded are skipped on subsequent runs."
--
-- That property is the whole reason COPY INTO exists. It makes the command
-- safe to schedule repeatedly without producing duplicates -- which is what
-- makes it *incremental* rather than merely *batch*.
--
-- Run the steps in order. Steps 3 and 5 are the ones worth watching.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 0. Setup
-- -----------------------------------------------------------------------------
USE CATALOG lakehouse_dev;
USE SCHEMA bronze;

-- =============================================================================
-- STEP 1 — Typed target table
--
-- COPY INTO can load into a table whose schema you already know. This is the
-- common case and needs no schema options at all.
-- =============================================================================
CREATE TABLE IF NOT EXISTS orders_copy_into (
  order_id     BIGINT,
  customer_id  STRING,
  order_date   DATE,
  amount       DECIMAL(12,2),
  region       STRING
);

COPY INTO orders_copy_into
FROM '/Volumes/lakehouse_dev/bronze/landing/orders_csv'
FILEFORMAT = CSV
FORMAT_OPTIONS (
  'header'          = 'true',
  'inferSchema'     = 'true',
  'timestampFormat' = 'yyyy-MM-dd'
);

SELECT '1. after first load' AS step, count(*) AS rows FROM orders_copy_into;
-- expected: 5

-- =============================================================================
-- STEP 2 — Run the EXACT SAME command again
--
-- This is the demonstration. Nothing changes.
-- =============================================================================
COPY INTO orders_copy_into
FROM '/Volumes/lakehouse_dev/bronze/landing/orders_csv'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true');

SELECT '2. after IDENTICAL re-run' AS step, count(*) AS rows FROM orders_copy_into;
-- expected: STILL 5
--
-- Zero duplicates. COPY INTO tracked which files it had already loaded and
-- skipped them. You can safely put this on an hourly schedule.

-- =============================================================================
-- STEP 3 — Prove there really are no duplicates
-- =============================================================================
SELECT
  '3. duplicate check' AS step,
  count(*)                  AS total_rows,
  count(DISTINCT order_id)  AS distinct_orders,
  CASE WHEN count(*) = count(DISTINCT order_id)
       THEN 'PASS — idempotent'
       ELSE 'FAIL — duplicates present'
  END AS verdict
FROM orders_copy_into;

-- =============================================================================
-- STEP 4 — force = 'true' breaks idempotency ON PURPOSE
--
-- The one option that overrides exactly-once. Useful for a deliberate reload
-- after fixing bad source data -- and a trap if you set it without meaning to.
-- =============================================================================
COPY INTO orders_copy_into
FROM '/Volumes/lakehouse_dev/bronze/landing/orders_csv'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true')
COPY_OPTIONS ('force' = 'true');          -- <-- reloads everything

SELECT
  '4. after force=true' AS step,
  count(*)                 AS total_rows,
  count(DISTINCT order_id) AS distinct_orders,
  CASE WHEN count(*) > count(DISTINCT order_id)
       THEN 'DUPLICATES — as expected with force=true'
       ELSE 'no duplicates'
  END AS verdict
FROM orders_copy_into;
-- expected: 10 total rows, 5 distinct -- every row loaded twice

-- Clean up the deliberate mess before moving on
TRUNCATE TABLE orders_copy_into;

-- =============================================================================
-- STEP 5 — Schemaless target + mergeSchema
--
-- FORMAT_OPTIONS vs COPY_OPTIONS is the distinction to hold onto:
--
--   FORMAT_OPTIONS  how the FILES ARE PARSED
--   COPY_OPTIONS    how the COPY BEHAVES
--
-- `mergeSchema` appears in BOTH and means subtly different things:
--   in FORMAT_OPTIONS -> infer and evolve while parsing
--   in COPY_OPTIONS   -> allow schema inference into a schemaless table
--
-- Schema-evolving loads typically set both, as here.
-- =============================================================================
CREATE TABLE IF NOT EXISTS orders_copy_into_schemaless;

COPY INTO orders_copy_into_schemaless
FROM '/Volumes/lakehouse_dev/bronze/landing/orders_json'
FILEFORMAT = JSON
FORMAT_OPTIONS (
  'mergeSchema' = 'true',
  'multiLine'   = 'false'      -- our generator writes JSON Lines
                               -- set 'true' for multi-line JSON objects
)
COPY_OPTIONS (
  'mergeSchema' = 'true'       -- lets the empty table acquire columns
);

SELECT '5. schemaless load' AS step, count(*) AS rows
FROM orders_copy_into_schemaless;

DESCRIBE TABLE orders_copy_into_schemaless;

-- =============================================================================
-- STEP 6 — Schema evolution
--
-- Load wave 3 (which adds promo_code) and note the difference from Auto Loader:
-- COPY INTO with mergeSchema absorbs the new column WITHOUT failing. There is
-- no UnknownFieldException here, and no restart needed.
--
-- The trade-off: no _rescued_data column either. Records that do not fit are
-- not preserved for you the way Auto Loader preserves them.
-- =============================================================================
COPY INTO orders_copy_into_schemaless
FROM '/Volumes/lakehouse_dev/bronze/landing/orders_json'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true')
COPY_OPTIONS ('mergeSchema' = 'true');

SELECT '6. after evolution' AS step, count(*) AS rows
FROM orders_copy_into_schemaless;

DESCRIBE TABLE orders_copy_into_schemaless;   -- promo_code should now exist

-- =============================================================================
-- STEP 7 — Selective load with a subquery
--
-- COPY INTO can transform on the way in. Useful for casting and pruning
-- without a separate silver step.
-- =============================================================================
CREATE TABLE IF NOT EXISTS orders_copy_into_typed (
  order_id   BIGINT,
  region     STRING,
  amount     DECIMAL(12,2)
);

COPY INTO orders_copy_into_typed
FROM (
  SELECT
    CAST(order_id AS BIGINT)      AS order_id,
    upper(trim(region))           AS region,
    CAST(amount AS DECIMAL(12,2)) AS amount
  FROM '/Volumes/lakehouse_dev/bronze/landing/orders_csv'
)
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true');

SELECT '7. typed load' AS step, * FROM orders_copy_into_typed ORDER BY order_id;

-- =============================================================================
-- Cleanup
-- =============================================================================
-- DROP TABLE IF EXISTS orders_copy_into;
-- DROP TABLE IF EXISTS orders_copy_into_schemaless;
-- DROP TABLE IF EXISTS orders_copy_into_typed;

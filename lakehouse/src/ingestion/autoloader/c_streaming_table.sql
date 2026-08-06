-- =============================================================================
-- SURFACE C — Streaming tables (the declarative object)
--
-- A standalone streaming table is "a table registered to Unity Catalog with
-- extra support for streaming or incremental data processing, defined outside
-- of a Lakeflow pipeline."
--
-- This is Databricks' CURRENT RECOMMENDATION for SQL users doing file
-- ingestion: "For a more scalable and robust file ingestion experience,
-- Databricks recommends that SQL users use streaming tables" -- in preference
-- to COPY INTO.
--
-- Target table: {catalog}.{bronze}.orders_streaming_table
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. Create with a schedule
--
-- Two things that are easy to get wrong:
--   * the STREAM keyword is MANDATORY for streaming semantics
--   * a PIPELINE IS AUTOMATICALLY CREATED for each streaming table. It runs on
--     SERVERLESS and does NOT consume SQL warehouse compute -- the warehouse
--     only monitors the update. Cost therefore scales with data volume, not
--     with warehouse size.
-- -----------------------------------------------------------------------------
CREATE OR REFRESH STREAMING TABLE lakehouse_dev.bronze.orders_streaming_table
  SCHEDULE EVERY 1 hour
  COMMENT 'Bronze orders — incremental, append-only, Auto Loader underneath'
  TBLPROPERTIES ('quality' = 'bronze')
AS SELECT
     *,
     _metadata.file_path AS _source_file,
     current_timestamp() AS _ingested_at
   FROM STREAM read_files(
     '/Volumes/lakehouse_dev/bronze/landing/orders_json',
     format           => 'json',
     inferColumnTypes => true
   );

-- -----------------------------------------------------------------------------
-- 2. Refresh semantics — the part that surprises people
--
-- A refresh "only evaluates new rows that have arrived after the last update,
-- and APPENDS ONLY THE NEW DATA."
--
-- Consequence: changing the table DEFINITION does not recalculate history.
-- Remove a filter and previously-excluded rows do NOT appear. The refresh is
-- incremental; it does not go back and look.
-- -----------------------------------------------------------------------------

-- Incremental refresh (normal operation)
REFRESH STREAMING TABLE lakehouse_dev.bronze.orders_streaming_table;

-- FULL refresh — recomputes from ALL source data.
-- This is the fix when you have edited the query and need history reprocessed.
-- REFRESH STREAMING TABLE lakehouse_dev.bronze.orders_streaming_table FULL;

-- -----------------------------------------------------------------------------
-- 3. Data quality with expectations
--
-- Expectations apply ONLY to streaming tables, materialized views and
-- temporary views. Three actions:
--
--   EXPECT (...)                            warn  — DEFAULT.
--                                           !! invalid records ARE WRITTEN !!
--   EXPECT (...) ON VIOLATION DROP ROW      drop  — excluded from output
--   EXPECT (...) ON VIOLATION FAIL UPDATE   fail  — halts, transaction rolls back
--
-- The default only REPORTS. If bad records must not reach the table, you need
-- DROP ROW -- plain EXPECT will not do it.
-- -----------------------------------------------------------------------------
CREATE OR REFRESH STREAMING TABLE lakehouse_dev.bronze.orders_validated (
  CONSTRAINT valid_order_id   EXPECT (order_id IS NOT NULL) ON VIOLATION DROP ROW,
  CONSTRAINT valid_amount     EXPECT (amount >= 0),                      -- warn only
  CONSTRAINT valid_region     EXPECT (region IN ('US','EU','APAC')) ON VIOLATION DROP ROW,
  CONSTRAINT has_order_date   EXPECT (order_date IS NOT NULL) ON VIOLATION FAIL UPDATE
)
COMMENT 'Bronze orders with quality gates — see the drop/warn/fail mix above'
AS SELECT *
   FROM STREAM read_files(
     '/Volumes/lakehouse_dev/bronze/landing/orders_json',
     format           => 'json',
     inferColumnTypes => true
   );

-- -----------------------------------------------------------------------------
-- 4. Inspect
-- -----------------------------------------------------------------------------
DESCRIBE EXTENDED lakehouse_dev.bronze.orders_streaming_table;

-- All three Auto Loader surfaces should agree exactly.
SELECT
  (SELECT count(*) FROM lakehouse_dev.bronze.orders_cloudfiles)       AS via_cloudfiles,
  (SELECT count(*) FROM lakehouse_dev.bronze.orders_read_files)       AS via_read_files,
  (SELECT count(*) FROM lakehouse_dev.bronze.orders_streaming_table)  AS via_streaming_table;

-- -----------------------------------------------------------------------------
-- 5. Cleanup
--
-- Dropping a streaming table also removes the pipeline that was created for it.
-- -----------------------------------------------------------------------------
-- DROP TABLE IF EXISTS lakehouse_dev.bronze.orders_streaming_table;
-- DROP TABLE IF EXISTS lakehouse_dev.bronze.orders_validated;

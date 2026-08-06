-- =============================================================================
-- SURFACE B — Auto Loader via the `read_files` SQL table-valued function
--
-- Same engine as surface A, reached from pure SQL. `read_files` "reads files
-- under a provided location and returns the data in tabular form", and when
-- used with the STREAM keyword it LEVERAGES AUTO LOADER underneath.
--
-- Two distinct uses, both shown below:
--   1. BATCH  — SELECT ... FROM read_files(...)          ad hoc exploration
--   2. STREAM — SELECT ... FROM STREAM read_files(...)   incremental ingest
--
-- Target table: {catalog}.{bronze}.orders_read_files
--
-- Replace ${catalog} / ${schema} below, or run this through a bundle SQL task
-- where the parameters are supplied for you.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 1. BATCH read — no state, no checkpoint, reads everything every time
--
-- Useful for inspecting what is actually in the landing zone before you commit
-- to an ingestion design. This is NOT incremental.
-- -----------------------------------------------------------------------------
SELECT *
FROM read_files(
  '/Volumes/lakehouse_dev/bronze/landing/orders_json',
  format => 'json'
)
LIMIT 20;

-- -----------------------------------------------------------------------------
-- 2. Inspect file-level metadata
--
-- The _metadata column exists on every file source but is only returned when
-- you select it EXPLICITLY -- it never appears in SELECT *.
-- -----------------------------------------------------------------------------
SELECT
  order_id,
  amount,
  _metadata.file_path,
  _metadata.file_size,
  _metadata.file_modification_time
FROM read_files(
  '/Volumes/lakehouse_dev/bronze/landing/orders_json',
  format => 'json'
)
ORDER BY order_id
LIMIT 10;

-- -----------------------------------------------------------------------------
-- 3. Named parameters and schema control
--
-- NOTE: options MUST use named-parameter syntax (`=>`), not positional.
--
-- WATCH THE DEFAULT: read_files defaults inferColumnTypes to TRUE, whereas
-- Auto Loader's cloudFiles.inferColumnTypes defaults to FALSE. Same idea,
-- opposite defaults -- an easy trap.
-- -----------------------------------------------------------------------------
SELECT *
FROM read_files(
  '/Volumes/lakehouse_dev/bronze/landing/orders_json',
  format            => 'json',
  inferColumnTypes  => true,
  schemaEvolutionMode => 'addNewColumns',
  -- schemaHints overrides specific inferred types without declaring the whole
  -- schema. It reaches into nested fields too (e.g. 'user_info.dob DATE').
  schemaHints       => 'order_date DATE, amount DOUBLE'
)
LIMIT 20;

-- -----------------------------------------------------------------------------
-- 4. INCREMENTAL ingest — the STREAM keyword
--
-- This is where read_files stops being a convenience and becomes Auto Loader.
-- The STREAM keyword is MANDATORY for streaming semantics.
--
-- Written as a streaming table because a bare SELECT cannot hold stream state;
-- see c_streaming_table.sql for the full treatment.
-- -----------------------------------------------------------------------------
CREATE OR REFRESH STREAMING TABLE lakehouse_dev.bronze.orders_read_files
COMMENT 'Auto Loader via read_files — SQL surface over the cloudFiles engine'
AS SELECT
     *,
     _metadata.file_path AS _source_file,
     current_timestamp() AS _ingested_at
   FROM STREAM read_files(
     '/Volumes/lakehouse_dev/bronze/landing/orders_json',
     format           => 'json',
     inferColumnTypes => true
     -- includeExistingFiles => false   -- process ONLY newly arrived files
   );

-- -----------------------------------------------------------------------------
-- 5. Verify — should match the cloudFiles surface exactly
-- -----------------------------------------------------------------------------
SELECT
  (SELECT count(*) FROM lakehouse_dev.bronze.orders_cloudfiles) AS via_cloudfiles,
  (SELECT count(*) FROM lakehouse_dev.bronze.orders_read_files) AS via_read_files;

-- Rescued records survive here too — same engine, same guarantees.
SELECT order_id, amount, _rescued_data
FROM lakehouse_dev.bronze.orders_read_files
WHERE _rescued_data IS NOT NULL;

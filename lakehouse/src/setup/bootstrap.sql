-- =============================================================================
-- Bootstrap — run ONCE before the first `databricks bundle deploy`
--
-- Creates the catalog that the bundle expects to already exist. Everything
-- else (schemas, volumes) is managed by the bundle itself, so this file is
-- deliberately tiny.
--
-- Run it in a SQL editor or notebook with a user that has CREATE CATALOG on
-- the metastore. If your catalog already exists, skip this entirely and just
-- point ${var.catalog} at it.
--
-- Domain 7 note: everything below is a Unity Catalog securable. Privileges
-- inherit DOWNWARD, so a grant here covers current *and future* schemas and
-- tables inside it.
-- =============================================================================

-- Change these to match the target you are bootstrapping
-- (lakehouse_dev / lakehouse_test / lakehouse_prod).
USE CATALOG system;  -- placeholder so the file parses standalone

-- -----------------------------------------------------------------------------
-- 1. Catalog
-- -----------------------------------------------------------------------------
CREATE CATALOG IF NOT EXISTS lakehouse_dev
  COMMENT 'Lakehouse lab — Databricks DE Associate study project';

-- -----------------------------------------------------------------------------
-- 2. Grants
--
-- The three-level chain. A user granted only SELECT on a table still gets
-- "permission denied" without USE CATALOG and USE SCHEMA -- these are
-- prerequisites for interacting with anything inside the container.
--
-- Best practice (per Databricks): grant to GROUPS, not individual users.
-- -----------------------------------------------------------------------------
-- GRANT USE CATALOG ON CATALOG lakehouse_dev TO `data-engineering`;
-- GRANT CREATE SCHEMA ON CATALOG lakehouse_dev TO `data-engineering`;

-- BROWSE lets people discover that objects exist and read their metadata
-- WITHOUT granting data access -- and unusually, without needing USE CATALOG.
-- GRANT BROWSE ON CATALOG lakehouse_dev TO `account users`;

-- -----------------------------------------------------------------------------
-- 3. Verify
-- -----------------------------------------------------------------------------
-- SHOW GRANTS ON CATALOG lakehouse_dev;

-- -----------------------------------------------------------------------------
-- Teardown (careful — this is destructive)
--
-- DROP on a MANAGED table deletes the underlying data files after the recovery
-- period (default 7 days, configurable 7-30, or disabled). DROP on an EXTERNAL
-- table removes only the metadata and leaves the files in place.
-- Everything in this lab is managed, so CASCADE really does delete the data.
-- -----------------------------------------------------------------------------
-- DROP CATALOG IF EXISTS lakehouse_dev CASCADE;

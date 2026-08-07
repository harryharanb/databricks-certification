# JDBC — three approaches, and which work on serverless

The part of the ingestion domain most often got wrong. **Serverless *can* reach external databases** — the constraint is about *governance*, not capability.

| # | Approach | Credentials come from | Serverless? | File |
|---|---|---|---|---|
| 1 | **Bundled connector** | Connection options | ✅ **Yes** | `c_bundled_connector.py` |
| 2 | **UC JDBC connection** | A UC `CONNECTION` securable | ✅ **Yes** | `a_uc_jdbc_connection.sql` · `b_read_via_connection.py` |
| 3 | **Raw inline JDBC** | `url` / `user` / `password` options | ❌ **No** | `d_raw_jdbc_classic.py` |

> The serverless limitation *"you must use Unity Catalog to connect to external data sources"* means **the driver and credentials must be UC-governed** — not that JDBC is unavailable. What's actually blocked is inline credentials, plus custom third-party Spark JARs (dedicated clusters only).

## Try them in this order

**1. Bundled connector first.** Databricks Runtime ships optimized connectors for PostgreSQL, SQL Server, MySQL/MariaDB, Snowflake, Redshift, BigQuery, Azure Synapse and HTTP. Nothing to install, nothing to create. **Serverless writes** work for PostgreSQL, SQL Server, MySQL, Snowflake and Redshift.

**2. UC JDBC connection** when your source has no bundled connector. Upload the driver JAR to a UC volume, `CREATE CONNECTION … TYPE JDBC`, then query with `.option("databricks.connection", …)` or SQL `remote_query()`. Supported on serverless, standard/dedicated (DBR 17.3 LTS+), and SQL warehouses (Pro/serverless 2025.35+).

**3. Raw inline JDBC** only on classic compute, only when neither of the above fits.

## UC JDBC connection limits

- **400 MiB** driver memory
- **No arbitrary DML** — no `UPDATE`, no `DELETE`
- Writes **append or overwrite whole tables only**, and only via the Spark Data Source API — `remote_query()` is read-only
- URL/host **cannot be overridden at query time**
- SSL certificates unsupported
- **Foreign catalogs incompatible**
- ⚠️ Target database and Databricks workspace **cannot share a VPC**

## ⚠️ A UC JDBC connection is not Lakehouse Federation

Different mechanisms — the docs state foreign catalogs are explicitly incompatible with UC JDBC connections. Worth keeping straight, since **Lakehouse Federation was removed from the May 2026 exam** but UC JDBC connections were not.

## Tuning (all three approaches)

| Option | Guidance |
|---|---|
| `partitionColumn` | Uniformly distributed, ideally **indexed** |
| `lowerBound` / `upperBound` | The split range |
| `numPartitions` | **Keep ≤ 50** — high values hurt the *remote* database |
| `fetchSize` | Too low → round trips; too high → OOM. Oracle defaults to 10 |
| Pushdown | Filter/aggregate in the source query, not in Spark |

## ⚠️ Same CI/CD gap as Lakeflow Connect

Approach 2 needs a UC connection, and **`connections` is not a bundle resource type**. The connection must be created out of band — see [`../../../docs/PROMOTION-RUNBOOK.md`](../../../docs/PROMOTION-RUNBOOK.md).

## Study notes

- [`../../../../de-associate/02-ingestion/08-jdbc-rest.md`](../../../../de-associate/02-ingestion/08-jdbc-rest.md)
- [`../../../../de-associate/01-platform/08-serverless-limitations.md`](../../../../de-associate/01-platform/08-serverless-limitations.md)

# 4.3 — Lakehouse Federation ⭐

> **Objective:** "Configure **Lakehouse Federation** with proper governance across the supported source Systems."
>
> Source: [Lakehouse Federation](https://docs.databricks.com/aws/en/query-federation/)

The **inbound** counterpart to Delta Sharing: query someone else's system **in place**, from Databricks, under Unity Catalog governance.

---

## What it is

> "Governed, **read-only** access to external data through Unity Catalog **foreign catalogs**, with **automatic query pushdown** and **fine-grained access controls at the table level**."

⚠️ **It does not migrate data.** Federation lets you *query external data where it lives*. Nothing is copied.

---

## ⭐ Two distinct approaches

This is the part most people miss — "Lakehouse Federation" is an umbrella over two different mechanisms:

| | **Query Federation** | **Catalog Federation** |
|---|---|---|
| **How** | Queries external **relational databases via JDBC** | Reads **foreign tables in object storage** directly |
| **Compute used** | ⭐ **Databricks AND the remote system** | ⭐ **Databricks only** |
| **Pushdown** | ⭐ **Automatic** to the remote system | N/A — reads files directly |
| **Cost/performance** | Bounded by the remote system | ⭐ **Better — "superior cost efficiency and performance"** |
| **Extra setup** | Connection (credentials + JDBC URL) → foreign catalog | Connection **+ storage credential + external location** |

> ⭐ **Catalog federation is the cheaper, faster path where it applies**, because the query never touches the source system's compute — Databricks reads the underlying files itself. Query federation is bounded by whatever the remote database can do.

---

## Supported sources ⭐

### Query Federation (JDBC to relational databases)

**MySQL · PostgreSQL · Teradata · Oracle · Amazon Redshift · Salesforce Data 360 · Snowflake · Microsoft SQL Server · Azure Synapse · Google BigQuery · Databricks**

### Catalog Federation (foreign tables in object storage)

**Legacy Databricks Hive metastore · external Hive metastore · AWS Glue metastore · Salesforce Data 360 · Snowflake**

⭐ **Snowflake and Salesforce Data 360 appear in both lists** — for those two you have a choice, and catalog federation is the better one.

⭐ **Catalog federation is the migration path off Hive.** Legacy Databricks Hive metastore, external Hive metastore, and AWS Glue are all catalog-federation sources — that's how you bring pre-Unity-Catalog estate under UC governance without moving files.

---

## Setup shape

Both approaches build on Unity Catalog:

```
Query Federation
   CONNECTION  (credentials + JDBC URL)
        └──→ FOREIGN CATALOG
                 └──→ tables, queryable from Databricks

Catalog Federation
   CONNECTION
   + STORAGE CREDENTIAL
   + EXTERNAL LOCATION   (for the table paths)
        └──→ FOREIGN CATALOG
                 └──→ tables, read directly from object storage
```

⚠️ **The connection is a UC securable** — and, as established in the auth deep dive, **`connections` is not a bundle resource type**, so it can't be deployed by `bundle deploy`. Federation setup is the same out-of-band problem.

> Storage credentials and external locations: [`../../de-associate/07-governance/01-managed-vs-external.md`](../../de-associate/07-governance/01-managed-vs-external.md) · the connection gap: [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md)

---

## Governance ⭐

Access control operates **at the table level** through Unity Catalog foreign catalogs. Administrators grant privileges to users on **specific tables within a foreign catalog** — the same `GRANT` model as any UC object.

⭐ **That's the "proper governance" the objective asks about:** federated tables aren't a governance bypass. They sit in the UC hierarchy, inherit privileges downward, and are subject to the same `USE CATALOG` → `USE SCHEMA` → `SELECT` chain.

> [`../../de-associate/07-governance/03-security-hierarchy.md`](../../de-associate/07-governance/03-security-hierarchy.md)

---

## ⚠️ Limitations

| Limitation | Consequence |
|---|---|
| ⭐ **Read-only — both approaches** | **No writes.** You cannot `INSERT`/`UPDATE`/`DELETE` through a foreign catalog |
| ⭐ **Not a migration tool** | "They enable querying external data in place" — if you need the data in Delta, that's an ETL job |
| Query federation performance | Bounded by the remote system, even with pushdown |

---

## Federation vs. the alternatives

| Need | Use |
|---|---|
| Query an external DB occasionally, in place, governed | ⭐ **Query federation** |
| Bring a Hive/Glue estate under UC without moving files | ⭐ **Catalog federation** |
| Query Snowflake or Salesforce Data 360 | ⭐ **Catalog federation** (cheaper than query federation) |
| **Ingest** external data into Delta on a schedule | **Lakeflow Connect / JDBC** → [`../../de-associate/02-ingestion/07-lakeflow-connect.md`](../../de-associate/02-ingestion/07-lakeflow-connect.md) |
| Give *your* data to someone else | **Delta Sharing** → [`02-d2d-vs-d2o.md`](02-d2d-vs-d2o.md) |
| **Write** to an external system | ❌ **Not federation** — bundled connector or UC JDBC connection |

⭐ **Federation vs. ingestion is the decision to get right.** Federation = query in place, read-only, always current, no copy. Ingestion = copy into Delta, writable, optimizable, but a pipeline to maintain. If a scenario needs the data optimized, joined at scale, or written to — ingest it.

---

## 🔑 Remember

- ⭐ **Federation is INBOUND** (read someone else's data); **Delta Sharing is OUTBOUND**
- ⭐⭐ **Two approaches: query federation (JDBC, remote compute) and catalog federation (object storage, Databricks compute only)**
- ⭐ **Catalog federation is cheaper and faster** where it applies
- **Query federation** sources: MySQL, PostgreSQL, Teradata, Oracle, Redshift, Salesforce Data 360, Snowflake, SQL Server, Azure Synapse, BigQuery, Databricks
- **Catalog federation** sources: ⭐ **legacy Hive metastore, external Hive metastore, AWS Glue**, Salesforce Data 360, Snowflake
- ⭐ **Catalog federation is the Hive/Glue migration path** — governance without moving files
- Built on a **connection** → **foreign catalog**; catalog federation also needs a **storage credential + external location**
- Governance is **table-level** through UC — normal `GRANT`, normal inheritance
- ⚠️ ⭐ **Both are READ-ONLY. Neither migrates data.**
- ⚠️ Connections **cannot be deployed by a bundle** — same out-of-band problem as elsewhere

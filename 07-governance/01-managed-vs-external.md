# 7.1 — Managed vs. External Tables ⭐

> **Objective:** **Differentiate between managed and external tables** in Unity Catalog and perform basic operations on them.

---

## The comparison table ⭐⭐

| | **Managed table** | **External table** |
|---|---|---|
| **Unity Catalog controls** | ⭐ **Governance AND data files** | ⭐ **Governance (metadata) only** |
| **Data location** | ⭐ **In the schema or catalog containing it** (UC-managed storage) | ⭐ **A path you specify** via `LOCATION` |
| **Lifecycle management** | Databricks manages read, write, storage, optimization | ⭐ **You manage** lifecycle, optimization, storage location and layout |
| ⭐ **`DROP TABLE` behavior** | ⭐ **Data files are DELETED** (after a recovery period) | ⭐ **Metadata removed, data files REMAIN** |
| **Automatic optimization** | ⭐ **Yes — predictive optimization** (OPTIMIZE, VACUUM, ANALYZE) | ❌ No |
| **Formats** | Delta Lake and Apache Iceberg | DELTA, CSV, JSON, AVRO, PARQUET, ORC, TEXT |
| **Requires external location** | No | ⭐ **Yes** — plus a storage credential |
| **Databricks recommends** | ⭐ **Yes — the default and recommended type** | Only for specific cases |

> ⭐⭐ **The one fact most likely to be tested: what `DROP TABLE` does.**
> **Managed → data is deleted. External → only metadata is removed; the files stay in cloud storage.**

---

## Managed tables

> "The **default and recommended** table type in Databricks," supporting both **Delta Lake and Apache Iceberg**. The system "assumes responsibility for all **read, write, storage, and optimization** functions."

### Storage

> "Data files for managed tables are stored in the **schema or catalog containing them**."

Managed storage locations can be assigned at the **metastore, catalog, or schema** level.

### Benefits (per the docs)

- **Reduced storage and compute costs**
- **Faster query performance** across client types
- **Automatic table maintenance and optimization**
- **Secure external access via open APIs**
- Support for **Delta Lake and Apache Iceberg**
- **Automatic platform feature upgrades**

### Key features

| Feature | Detail |
|---|---|
| ⭐ **Predictive optimization** | Automatically runs **`OPTIMIZE`, `VACUUM`, and `ANALYZE`**. ⭐ **Enabled by default for all new accounts created on or after November 11, 2024** |
| **Catalog commits** | Multi-statement transactions across tables when `delta.feature.catalogManaged` is enabled |
| **Metadata caching** | In-memory transaction metadata caching — **enabled by default and non-configurable** |

### ⭐ DROP behavior & recovery

> When dropping a managed table, "Databricks **deletes the data files in cloud storage after the recovery period expires (default 7 days)**."

- Recovery period configurable **between 7–30 days** at catalog or schema level
- Can be **disabled entirely**

> ⭐ Nuance worth holding: dropping a managed table doesn't destroy data *instantly* — there's a **default 7-day recovery window**.

### Creation

```sql
-- Delta Lake (default)
CREATE TABLE <catalog>.<schema>.<table> (<column-specification>);

-- Apache Iceberg
CREATE TABLE <catalog>.<schema>.<table> (<column-specification>) USING iceberg;
```

```python
spark.createDataFrame([], schema).write.saveAsTable("<catalog>.<schema>.<table>")
```

> ⭐ **No `LOCATION` clause = managed table.** That's the syntactic tell.

---

## External tables

> External tables "store data files in cloud object storage while the catalog manages **metadata and governance**." The system **does not manage** the data's lifecycle, optimization, storage location, or layout.

### Requirements ⭐

**Storage setup:**
- ⭐ An **external location** registered in Unity Catalog
- ⭐ A **storage credential** configured for cloud access

**Permissions:**
- ⭐ **`CREATE EXTERNAL TABLE`** on the **external location**
- **`USE CATALOG`** on the parent catalog
- **`USE SCHEMA`** on the parent schema
- **`CREATE TABLE`** on the parent schema

### Creation

```sql
CREATE TABLE <catalog>.<schema>.<table-name> (<column-name> <data-type>)
LOCATION 's3://<bucket-path>/<table-directory>';
```

```python
(df.write
   .option("path", "s3://<bucket-path>/<table-directory>")
   .saveAsTable("<catalog>.<schema>.<table-name>"))
```

> ⭐ **The `LOCATION` clause (or `.option("path", ...)`) is what makes a table external.**

⚠️ Table paths must contain only **ASCII characters and standard symbols**.

### ⭐ DROP behavior

> "Unity Catalog **removes the table metadata but does not delete the underlying data files**." You must **manually delete** cloud storage data if needed.

### Supported formats

`DELTA` · `CSV` · `JSON` · `AVRO` · `PARQUET` · `ORC` · `TEXT`

### ⚠️ Limitations

- **Metadata updates via external systems don't sync automatically** with Unity Catalog — requires **`MSCK REPAIR TABLE`**
- No automatic optimization
- Databricks **recommends managed tables for most use cases**

### When external tables are the right answer ⭐

- Data in a format **not compatible** with managed tables
- ⭐ **Non-Databricks clients need direct access** to the files
- Data must live in a **specific, externally-controlled location**
- Migrating existing data **in place**, without copying

---

## Storage credentials & external locations ⭐

These are the plumbing that makes external tables possible.

| Object | Definition |
|---|---|
| ⭐ **Storage credential** | "An **authentication and authorization mechanism** for accessing data stored on your cloud tenant" — e.g. an **IAM role** for S3 |
| ⭐ **External location** | "Combines a **cloud storage path** with a **storage credential** that authorizes access to the specified path" |

> ⭐ **The relationship:** the **storage credential authenticates**; the **external location pairs that credential with a specific path**. **Multiple external locations can share one storage credential.**

```
STORAGE CREDENTIAL  (the IAM role — "how do I authenticate?")
        │
        ├──→ EXTERNAL LOCATION  s3://bucket/finance/   ("where can I go?")
        └──→ EXTERNAL LOCATION  s3://bucket/sales/
```

- Both are **metastore-level objects** (Domain 1)
- Access to create/use **storage credentials should be restricted** to users who need to create external locations
- External location permissions should be limited to those creating **external tables, volumes, or managed storage locations**
- For **managed storage**, admins assign managed storage locations at the **metastore, catalog, or schema** level by referencing external location objects

---

## 🔑 Remember

- ⭐⭐ **Managed = UC governs data + storage.** **External = UC governs metadata only.**
- ⭐⭐ **`DROP` a managed table → data files deleted.** **`DROP` an external table → data files REMAIN.**
- ⭐ Managed table drop has a **default 7-day recovery period** (configurable **7–30 days**, or disabled)
- ⭐ **No `LOCATION` = managed. `LOCATION` = external.**
- Managed data lives **in the schema or catalog containing it**
- ⭐ **Predictive optimization** (auto `OPTIMIZE`/`VACUUM`/`ANALYZE`) — managed only; **default for accounts created on/after Nov 11, 2024**
- Managed supports **Delta Lake and Iceberg**; external also supports **CSV, JSON, AVRO, PARQUET, ORC, TEXT**
- External tables need ⭐ **an external location + storage credential**, and the ⭐ **`CREATE EXTERNAL TABLE`** privilege on the location
- ⚠️ External table metadata changed outside Databricks needs **`MSCK REPAIR TABLE`**
- ⭐ **Storage credential = authentication (IAM role)** · **External location = credential + path**
- **Multiple external locations can share one storage credential**
- ⭐ **Managed tables are the default and Databricks' recommendation**

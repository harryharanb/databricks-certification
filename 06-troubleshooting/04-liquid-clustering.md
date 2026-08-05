# 6.4 — Liquid Clustering ⭐

> **Objective:** Understand the features of **Liquid Clustering** and predictive optimization.

---

## What it is ⭐

A **data layout optimization** that ⭐ **supersedes traditional partitioning and Z-ORDER indexing**. It works by "**automatically organizing data based on clustering keys**," and — critically — allows ⭐ **redefining those keys without rewriting existing data**.

Applies to tables, **streaming tables, and materialized views**.

---

## ⭐⭐ Versus partitioning and Z-ORDER

| | **Partitioning** | **Z-ORDER** | ⭐ **Liquid clustering** |
|---|---|---|---|
| Keys changeable later | ❌ Requires full rewrite | ❌ | ⭐ **Yes, without rewriting data** |
| Handles high cardinality | ⚠️ Poorly (small-file explosion) | Better | ⭐ **Yes** |
| Handles skew | ❌ | ⚠️ | ⭐ **Yes** |
| Concurrent writes | ⚠️ Conflict-prone | ⚠️ | ⭐ **Supported** |
| Adapts to query patterns | ❌ Static | ❌ | ⭐ **Yes** (with `AUTO`) |

> ⭐⭐ **The headline: partition keys are permanent, clustering keys are not.** Getting partitioning wrong means rewriting the table; getting clustering keys wrong means running `ALTER TABLE … CLUSTER BY`.

⚠️ **Liquid clustering is incompatible with existing partitioning or Z-ORDER** — a table uses one approach or the other.

---

## When to use it ⭐

> **Databricks recommends liquid clustering for ALL NEW TABLES**, particularly when:

- ⭐ Queries **filter on high-cardinality columns**
- ⭐ Tables exhibit **significant data skew**
- ⭐ Tables **grow rapidly** and require ongoing maintenance
- ⭐ **Concurrent write operations** are necessary
- ⭐ **Access patterns vary or change** frequently
- ⭐ Partition keys prove **either too granular or too coarse**

> ⭐ Note the connection to `03-skew-shuffle-spill.md`: **liquid clustering is a data-layout answer to skew**, complementary to AQE's runtime answer.

---

## Enabling it ⭐

### New tables

```sql
CREATE TABLE table1 (col0 INT, col1 STRING) CLUSTER BY (col0);
```

### Existing (unpartitioned) tables

```sql
ALTER TABLE <table_name> CLUSTER BY (<clustering_columns>);
```

### Converting partitioned tables (DBR 18.1+)

```sql
ALTER TABLE <table_name> REPLACE PARTITIONED BY WITH CLUSTER BY [(<columns>) | AUTO];
```

---

## Automatic liquid clustering — `CLUSTER BY AUTO` ⭐⭐

```sql
CREATE TABLE table1 (col0 INT, col1 STRING) CLUSTER BY AUTO;
```

- Available from ⭐ **DBR 15.4 LTS+**
- ⭐ **Leverages predictive optimization** to intelligently **select clustering keys based on query patterns**
- ⭐ **Automatically adapts keys when usage patterns shift**
- ⭐ Adjusts **only when performance gains justify the clustering cost**

> ⭐⭐ **`CLUSTER BY AUTO` is the link between the two halves of objective 4** — it's liquid clustering *driven by* predictive optimization. Expect a question that connects them.

---

## Clustering key guidelines ⭐

| Guideline | Detail |
|---|---|
| ⭐ **Maximum keys** | ⭐ **Four per table** |
| **Choose** | Columns **most frequently appearing in query filters** |
| ⭐ **Supported types** | **Date, Timestamp, String, Integer variants, Float, Double, Decimal** |
| ⚠️ **Not supported** | ⭐ **Complex types — Struct, Map, Array** |
| ⭐ **Statistics required** | Keys must have statistics collected — ⭐ **Delta collects on the first 32 columns by default** |

> ⭐ **The 32-column default matters:** a clustering key beyond the first 32 columns has no statistics, so clustering won't work until you adjust stats collection.

---

## Triggering clustering ⭐

```sql
-- Incremental clustering
OPTIMIZE table_name;

-- Complete reclustering (especially after changing keys)
OPTIMIZE table_name FULL;
```

⭐ **Predictive optimization automatically runs `OPTIMIZE` for enabled tables** — so on managed tables you often don't run it manually at all.

> ⭐ **Use `OPTIMIZE … FULL` after changing clustering keys** — otherwise only new data is clustered by the new keys.

---

## Requirements ⭐

| Requirement | Value |
|---|---|
| ⭐ **Delta Lake** | **DBR 15.4 LTS and above** |
| **Apache Iceberg** | DBR 16.4 LTS (public preview); 18.0+ for v3 features |
| ⭐ **Minimum for reads/writes** | **DBR 13.3 LTS** |
| **Protocol** | Delta **writer version 7**, **reader version 3** |

---

## ⚠️ Limitations

- ⭐ **Incompatible with existing partitioning or Z-ORDER**
- ⭐ "**Streaming tables and materialized views created in Lakeflow pipelines are not supported**" for partition-to-clustering conversion
- Tables using **Delta Sharing with partition filtering** cannot convert
- **Automatic clustering unavailable for Apache Iceberg v2 managed tables**
- DBR 15.1 and below: clustering on write **doesn't support filtered or aggregated source queries**

---

## 🔑 Remember

- ⭐⭐ **Liquid clustering REPLACES partitioning and Z-ORDER** — a table uses one or the other
- ⭐⭐ **Clustering keys can be changed WITHOUT rewriting data** — the core advantage over partitioning
- ⭐ **Databricks recommends it for all new tables**
- ⭐ Best for: **high-cardinality filters · data skew · fast-growing tables · concurrent writes · changing access patterns · partition keys too granular or too coarse**
- ⭐ Syntax: **`CLUSTER BY (cols)`** on create · **`ALTER TABLE … CLUSTER BY (…)`** on existing · **`REPLACE PARTITIONED BY WITH CLUSTER BY`** (DBR 18.1+)
- ⭐⭐ **`CLUSTER BY AUTO`** (DBR 15.4 LTS+) uses **predictive optimization to pick and adapt keys from query patterns**
- ⭐ **Maximum 4 clustering keys**
- ⭐ Supported key types: **Date, Timestamp, String, Integer, Float, Double, Decimal** — ⚠️ **no Struct/Map/Array**
- ⭐ Keys need **statistics**; Delta collects on the **first 32 columns** by default
- ⭐ **`OPTIMIZE`** clusters incrementally · **`OPTIMIZE … FULL`** reclusters completely (use after changing keys)
- ⭐ **Predictive optimization runs `OPTIMIZE` automatically** for enabled tables
- Requires **DBR 15.4 LTS+** (Delta); **13.3 LTS** minimum to read/write

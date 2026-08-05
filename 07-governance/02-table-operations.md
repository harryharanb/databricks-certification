# 7.2 — Table Operations & Conversion

> **Objective:** …and perform **basic operations (create, modify, delete, and convert** between managed and external tables) on them.

The objective names four operations: **create, modify, delete, convert**.

---

## Create

**Managed** — no `LOCATION`:
```sql
CREATE TABLE main.sales.orders (
  order_id BIGINT,
  amount   DECIMAL(10,2)
);

CREATE TABLE main.sales.orders_iceberg (...) USING iceberg;
```

**External** — with `LOCATION`:
```sql
CREATE TABLE main.sales.orders_ext (
  order_id BIGINT,
  amount   DECIMAL(10,2)
)
LOCATION 's3://my-bucket/orders/';
```

**CTAS** (create table as select):
```sql
CREATE OR REPLACE TABLE main.sales.silver_orders AS
SELECT * FROM main.sales.bronze_orders;
```

---

## Modify

| Operation | Syntax |
|---|---|
| Add a column | `ALTER TABLE t ADD COLUMN new_col STRING;` |
| Drop a column | `ALTER TABLE t DROP COLUMN col_a;` |
| Rename a column | `ALTER TABLE t RENAME COLUMN old TO new;` |
| Rename the table | `ALTER TABLE t RENAME TO new_name;` |
| Set a comment | `COMMENT ON TABLE t IS 'description';` |
| Set properties | `ALTER TABLE t SET TBLPROPERTIES ('key' = 'value');` |
| Add a constraint | `ALTER TABLE t ADD CONSTRAINT c CHECK (amount >= 0);` |
| Set NOT NULL | `ALTER TABLE t ALTER COLUMN amount SET NOT NULL;` |
| ⭐ **Change owner** | `ALTER TABLE t OWNER TO \`group-name\`;` |

> Constraint detail is in Domain 3 → `../03-transformation/08-data-quality.md`.

---

## Delete

```sql
DROP TABLE main.sales.orders;
DROP TABLE IF EXISTS main.sales.orders;
```

⭐ **The critical difference:**

| Table type | What `DROP` does |
|---|---|
| **Managed** | Metadata removed **and data files deleted** after the recovery period (**default 7 days**, configurable 7–30, or disabled) |
| **External** | ⭐ **Metadata removed only — data files remain in cloud storage** |

Related:
```sql
TRUNCATE TABLE t;   -- removes all rows, keeps the table
```

---

## Convert external → managed ⭐

### Syntax ⭐

```sql
-- External table → managed
ALTER TABLE catalog.schema.table_name SET MANAGED;

-- Foreign table → managed (MOVE or COPY is REQUIRED)
ALTER TABLE source_table SET MANAGED { MOVE | COPY };
```

> ⭐ **External tables take no `MOVE`/`COPY` option. Foreign tables require one.** That asymmetry is a clean, testable detail.

### Requirements

**External tables:**
- ⭐ **Delta Lake format**
- ⭐ **Databricks Runtime 17.3 LTS or above**
- Readers/writers on **Runtime 15.4 LTS or newer**
- **No conflicting `OPTIMIZE` jobs** during conversion

**Foreign tables:**
- Delta Lake format
- **Hive metastore / Glue Federation** setup
- Runtime 17.3 or above
- ⭐ **`OWNER` or `MANAGE`** permissions on the table

### What is preserved ⭐

> Conversion retains "table configurations, including **name, settings, permissions, and views**, and **retains table history**."

### How it runs

Two phases for external tables:

| Phase | Behavior |
|---|---|
| **1. Initial copy** | ⭐ **No downtime** — data transfers while reads/writes continue |
| **2. Switch** | ⭐ **Brief downtime** — writers temporarily blocked; **readers on newer runtimes unaffected** |

**Estimated copy times:** ~**6 minutes for 100 GB** → ~**1.5 hours for 10 TB**.

### Data retention & rollback ⭐

> "Databricks **retains the data in your Unity Catalog external location for 14 days** to allow rollback."

After 14 days, with **predictive optimization** enabled, data is **automatically deleted**. Manual `VACUUM` cleanup is available on Runtime 17.3 LTS+.

### Reverse conversion ⭐

```sql
-- Roll back to external (within 14 days)
ALTER TABLE catalog.schema.table_name UNSET MANAGED;
```

⭐ **Foreign tables converted with `MOVE`** require **two steps**: `UNSET MANAGED` first, **then `DROP`** to re-federate.

### ⚠️ Limitations

- **Time travel by timestamp unavailable** for post-conversion commits before rollback
- **Path-based redirect adds latency** — ⭐ **name-based access recommended**
- **Cross-region storage locations may incur additional transfer costs**

---

## 🔑 Remember

- ⭐ **No `LOCATION` → managed** · **`LOCATION` → external**
- ⭐⭐ **`DROP`: managed deletes data (after ~7-day recovery); external keeps the files**
- Modify with **`ALTER TABLE`**: add/drop/rename column, rename table, set properties, add constraints, ⭐ **`OWNER TO`**
- ⭐ **`ALTER TABLE … SET MANAGED`** converts external → managed
- ⭐ **External tables: no `MOVE`/`COPY` option. Foreign tables: `MOVE` or `COPY` required.**
- Requires ⭐ **Delta format + DBR 17.3 LTS+**
- ⭐ Conversion **preserves name, settings, permissions, views, and table history**
- Two phases: ⭐ **initial copy (no downtime)** then **switch (brief downtime, writers blocked)**
- ⭐ **Data retained 14 days in the external location for rollback**
- ⭐ **`ALTER TABLE … UNSET MANAGED`** rolls back (within 14 days)
- Foreign tables converted with `MOVE`: **`UNSET MANAGED` then `DROP`**
- ⚠️ **Prefer name-based access over path-based** after conversion

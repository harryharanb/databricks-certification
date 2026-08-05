# 🔁 Domain 7 — Pre-Exam Cheat Sheet

**15% · ~7 questions.** ⚠️ Shrank from ~1/3 of the old exam. **Delta Sharing and Lakehouse Federation are REMOVED.**

---

## Numbers & dates ⭐

| Fact | Value |
|---|---|
| Managed table drop recovery period | **7 days default** (configurable **7–30**, or disabled) |
| Predictive optimization default from | **November 11, 2024** (new accounts) |
| External→managed conversion rollback window | **14 days** |
| Conversion requires | **Delta format + DBR 17.3 LTS+** |
| Conversion copy time | ~**6 min / 100 GB** → ~**1.5 h / 10 TB** |
| Row filters/column masks require | **DBR 12.2 LTS+** |
| Dynamic views on dedicated compute | **DBR 15.4 LTS+** |
| Account/workspace identity limits | **10,000** users+SPs · **5,000** groups |

---

## Managed vs. external ⭐⭐

| | **Managed** | **External** |
|---|---|---|
| UC controls | ⭐ **Governance + data** | ⭐ **Governance only** |
| Data location | In its schema/catalog | Your `LOCATION` path |
| ⭐ **`DROP`** | ⭐ **Data DELETED** (after ~7-day recovery) | ⭐ **Data REMAINS** |
| Auto-optimization | ⭐ **Yes** (predictive: OPTIMIZE/VACUUM/ANALYZE) | ❌ No |
| Formats | Delta + Iceberg | + CSV, JSON, AVRO, PARQUET, ORC, TEXT |
| Recommended | ⭐ **Yes, the default** | Specific cases only |

- ⭐ **No `LOCATION` = managed · `LOCATION` = external**
- External needs ⭐ **external location + storage credential** + **`CREATE EXTERNAL TABLE`** on the location
- ⚠️ External metadata changed externally → **`MSCK REPAIR TABLE`**
- ⭐ **Storage credential = authentication (IAM role)** · **External location = credential + path**; **many locations can share one credential**

**Conversion:**
- ⭐ **`ALTER TABLE … SET MANAGED`** (external: **no** MOVE/COPY · foreign: **MOVE|COPY required**)
- ⭐ Preserves **name, settings, permissions, views, history**
- ⭐ **Initial copy = no downtime**, **switch = brief downtime** (writers blocked)
- ⭐ **14-day rollback: `ALTER TABLE … UNSET MANAGED`**

---

## Hierarchy & principals ⭐

```
METASTORE → CATALOG → SCHEMA → tables/views/volumes/functions/models
     └── external locations · storage credentials · connections
```

- ⭐⭐ **Privileges inherit DOWNWARD** — schema grant covers **current AND future** tables
- ⭐⭐ **`USE CATALOG` + `USE SCHEMA` + `SELECT`** — all three needed
- Principals: ⭐ **users (email) · groups (name) · service principals (`applicationId`)**
- ⭐ **Identity federation on by default, cannot be disabled**
- ⭐ **Account groups (standard) vs workspace-local groups (legacy)**
- **Metastore admin is optional**
- ⭐ Best practices: **grant to GROUPS not users** · **own objects with groups** · ⭐ **`MODIFY` on prod → service principals only** · **catalogs are the isolation unit**

---

## Privileges ⭐

| Privilege | Grants |
|---|---|
| ⭐ **`SELECT`** | Read tables/views/MVs |
| ⭐ **`MODIFY`** | Insert/update/delete |
| **`READ VOLUME`/`WRITE VOLUME`** | ⭐ Volume files (**not** SELECT/MODIFY) |
| ⭐ **`USE CATALOG`/`USE SCHEMA`** | ⭐ **Prerequisites for everything** |
| ⭐ **`BROWSE`** | ⭐ **Discover metadata WITHOUT `USE` privileges** or data access |
| ⭐ **`MANAGE`** | Control privileges, transfer ownership, delete |
| ⭐ **`ALL PRIVILEGES`** | ⚠️⭐⭐ **EXCLUDES `MANAGE`**, `EXTERNAL USE SCHEMA`, `EXTERNAL USE LOCATION` |
| **`APPLY TAG`** | Tag objects (→ ABAC) |
| **`EXECUTE`** | Functions/models |
| **`REFRESH`** | Materialized views |

- ⭐ **Creating a VIEW requires `CREATE TABLE`** (no `CREATE VIEW` privilege exists)
- ⭐ **Ownership > privileges** — updating a view definition needs **ownership**, not `MANAGE`
- Grantors: **owner · catalog/schema owner · `MANAGE` · metastore admin**

---

## GRANT / REVOKE / DENY ⭐

```sql
GRANT  <priv> ON <type> <name> TO   <principal>
REVOKE <priv> ON <type> <name> FROM <principal>
ALTER  <type> <name> OWNER TO <principal>
SHOW GRANTS ON TABLE t;
```

The three-level pattern:
```sql
GRANT USE CATALOG ON CATALOG main         TO `finance-team`;
GRANT USE SCHEMA  ON SCHEMA  main.default TO `finance-team`;
GRANT SELECT      ON TABLE   main.default.t TO `finance-team`;
```

- ⭐ **`REVOKE` succeeds even if never granted**
- ⭐ Only a **metastore admin** can transfer **view/function/model** ownership to **any** user
- UI: **Catalog → object → Permissions tab → Grant/Revoke**

### ⚠️⭐ DENY

- ⭐⭐ **`DENY` is `hive_metastore` ONLY — NOT supported by Unity Catalog**
- ⭐ **Takes precedence over any explicit or implicit grant**; **cascades downward**
- ⭐⭐ **Undo a `DENY` with `REVOKE`, NOT `GRANT`**

---

## Row filters & column masks ⭐⭐

- ⭐ **Row filter = which ROWS** — `ALTER TABLE … SET ROW FILTER`; ⭐ **returns `FALSE` to EXCLUDE**
- ⭐ **Column mask = which VALUES** — `ALTER TABLE … ALTER COLUMN … SET MASK`; ⭐ **one per column**, return type must match/cast
- Both are **SQL UDFs at query time**, ⭐ **managed by the table owner**
- ⭐⭐ **`is_account_group_member()` = account groups (USE THIS)** · **`is_member()` = workspace-local, LEGACY**
- **`session_user()`** = user's **email address**
- **Dynamic views**: `CASE`/`WHERE` logic; ⭐ **don't also grant direct table access**
- Performance: **simple UDFs · `CASE` over mapping tables · few args · SQL over Python · no error-throwing expressions** (`try_divide`)
- ⚠️⭐⭐ **Type mismatch silently → `NULL` without ANSI mode → enable `spark.sql.ansi.enabled = true`**
- ⚠️ **Cannot apply to VIEWS** · ⭐ **time travel doesn't work with RLS** · no clones · DBR **12.2 LTS+**
- ⭐ **Security is prioritized over query optimization**

---

## ABAC policies ⭐⭐

- ⭐ **Attribute-based**, driven by ⭐ **governed tags**
- ⭐ Attach at **catalog, schema, or table**; **evaluated dynamically at query time**
- ⭐ Three types: **row filter · column mask · GRANT (Beta, `EXECUTE` on models only)**
- Applies to **tables, materialized views, streaming tables**
- ⭐⭐ **Activates AUTOMATICALLY when an object matches the tag — including NEW tables**

| | Table-level filters/masks | **ABAC** |
|---|---|---|
| Bound to | One table | ⭐ **Catalog/schema/table** |
| New tables | ❌ Manual | ⭐ **Automatic via tags** |
| Managed by | Table owner | ⭐ **Admins, centrally** |
| Performance | UDF per table | ⭐ **Better** |
| Databricks says | Supported | ⭐⭐ **RECOMMENDED** |

> ⭐⭐ **"Sensitive columns across many tables, new tables added regularly, consistent masking" → ABAC policies with governed tags.**

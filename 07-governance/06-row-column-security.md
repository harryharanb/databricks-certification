# 7.6 — Row Filters & Column Masks ⭐⭐

> **Objective:** Understand **column-level masking and row-level security** to restrict data visibility **based on user groups**.

---

## Three mechanisms — know which is which ⭐⭐

| | **Dynamic views** | **Row filters / column masks** | **ABAC policies** |
|---|---|---|---|
| **What it is** | A **view** wrapping the base table with filtering logic | ⭐ **SQL UDFs bound to a table** | ⭐ **Tag-driven policies at catalog/schema level** |
| **Applied to** | The view | ⭐ **The table itself** | ⭐ **Anything matching a governed tag** |
| **Managed by** | View creator | ⭐ **The table owner** | ⭐ **Admins, centrally** |
| **Scope** | One view | One table | ⭐ **Entire catalogs/schemas at once** |
| **Databricks' stance** | Useful for curated/transformed shares | Supported | ⭐ **Recommended** |

> ⭐⭐ **Objective 3 covers row filters/column masks. Objective 4 covers ABAC.** ABAC (`07-abac-policies.md`) is what Databricks **recommends** — that's the likely "best answer" in a scenario.

---

## Row filters ⭐

> "Row filters restrict **which rows** a user can see in a table. The filter is a **SQL user-defined function (UDF)** that **evaluates each row at query time**."

| Detail | |
|---|---|
| **Bound with** | ⭐ **`ALTER TABLE … SET ROW FILTER`** |
| **Managed by** | ⭐ **The table owner** |
| **Return semantics** | ⭐ **Returns `FALSE` to EXCLUDE the row** |
| **Typical uses** | Region, department, or account-level restrictions |

### Example

```sql
-- 1. Create the filter UDF
CREATE FUNCTION region_filter(region STRING)
RETURN BOOLEAN
RETURN is_account_group_member('admins') OR region = 'US';

-- 2. Bind it to the table
ALTER TABLE main.sales.orders
SET ROW FILTER region_filter ON (region);
```

Admins see everything; everyone else sees only `US` rows.

---

## Column masks ⭐

> "The mask is a **SQL UDF that takes the column value as input** and returns **the original value or a masked version**."

| Detail | |
|---|---|
| **Applied with** | ⭐ **`ALTER TABLE … ALTER COLUMN … SET MASK`** |
| **Limit** | ⭐ **One mask per column** |
| **Return type** | ⭐ **Must match or be castable to the column's data type** |
| **Inputs** | ⭐ **Can accept multiple columns** for conditional masking logic |

### Example

```sql
-- 1. Create the mask UDF
CREATE FUNCTION ssn_mask(ssn STRING)
RETURN STRING
RETURN CASE
  WHEN is_account_group_member('hr') THEN ssn
  ELSE 'XXX-XX-' || substring(ssn, 8, 4)
END;

-- 2. Apply it to the column
ALTER TABLE main.hr.employees
ALTER COLUMN ssn SET MASK ssn_mask;
```

---

## The group-membership functions ⭐⭐

The objective says "based on **user groups**" — these are the functions that do it:

| Function | Returns |
|---|---|
| ⭐ **`is_account_group_member('group')`** | `TRUE` if the current user is a member of an **account-level group** |
| ⚠️ **`is_member('group')`** | `TRUE` for **workspace-level** group membership — ⭐ **legacy compatibility** |
| **`session_user()`** | ⭐ "Returns the current user's **email address**" |
| **`current_user()`** | The current user |

> ⭐⭐ **Use `is_account_group_member()`, not `is_member()`.** Recall from `03-security-hierarchy.md`: **account groups are the modern standard**; workspace-local groups are legacy. `is_member()` exists only for backward compatibility.

---

## Dynamic views

Views that implement row/column security and masking through query logic.

### Column-level security

```sql
CREATE VIEW sales_redacted AS
SELECT
  user_id,
  CASE WHEN is_account_group_member('auditors') THEN email
       ELSE 'REDACTED' END AS email,
  country, product, total
FROM sales_raw;
```

### Row-level security

```sql
CREATE VIEW sales_filtered AS
SELECT * FROM sales_raw
WHERE is_account_group_member('managers') OR total <= 1000000;
```

> Docs example: "only members of the `managers` group can view transaction amounts when they exceed $1,000,000."

### Data masking with regex

Display email **domains** to everyone while restricting **full addresses** to authorized groups.

### Requirements ⭐

- **SQL warehouse**, **standard access mode** compute, or **dedicated access mode (DBR 15.4 LTS+)**
- **Serverless compute** enabled for optimal filtering
- ⭐ **"Avoid granting direct table access to users querying dynamic views"** — otherwise they bypass the view entirely

---

## Performance guidance ⭐

The docs give specific optimization advice for filter/mask UDFs:

- ⭐ Use **simple UDFs with minimal expressions**
- ⭐ **Prefer `CASE` statements over mapping tables**
- **Limit distinct column masks** on large tables
- ⭐ **Reduce UDF arguments** to enable query optimization
- **Avoid excessive `AND` conjuncts** in row filters
- ⭐ Use **deterministic expressions that won't throw errors**
- ⭐ **Favor SQL UDFs over Python** implementations

> ⭐ Key caution: "Expressions that **can throw errors** (such as ANSI division) **prevent the SQL compiler from pushing operations down** in the query plan." Use **`try_divide`** instead of `/`.

---

## ⚠️ The data-type mismatch trap ⭐

> Type mismatches between table columns and UDF parameters can cause **silent failures**. With **ANSI mode disabled**, uncastable values **silently convert to `NULL`**.

**Example:** a `STRING` column passed to an `INT` parameter — values like `'exec'` become `NULL` silently, so **the filter returns incorrect result sets**.

> ⭐⭐ **The docs strongly recommend enabling ANSI mode (`spark.sql.ansi.enabled = true`) to surface these errors immediately.** A silently-wrong security filter is far worse than a loud failure.

---

## ⚠️ Limitations ⭐

| Limitation | Detail |
|---|---|
| **Runtime** | ⭐ Requires **DBR 12.2 LTS or newer** |
| ⭐ **Views** | ⭐ **Cannot apply row filters/column masks to views** |
| **Iceberg REST catalog / Unity REST APIs** | Incompatible |
| **Delta Lake APIs** | Not supported |
| **`MERGE`** | Restrictions with nested or aggregated policies |
| ⭐ **Time travel** | ⭐ **Time travel queries don't work with row-level security** |
| **Clones** | Deep/shallow clones **unsupported** on protected tables |
| **AI Search indexes** | Cannot be created from filtered/masked tables |
| **Circular dependencies** | Not permitted |
| ⭐ **Dedicated compute** | Requires **serverless compute enforcement** on dedicated access mode; **read-only below DBR 16.3**, write restrictions on earlier versions |

---

## Security model ⭐

> Access controls **prevent users from viewing base table values before filtering or masking**. When **optimization conflicts with security, the system prioritizes data protection** — which may impact query performance.

> ⭐ **Security wins over performance.** If a question frames it as a trade-off, that's the principle.

---

## 🔑 Remember

- ⭐⭐ **Row filter = which ROWS** (`ALTER TABLE … SET ROW FILTER`) · **Column mask = which VALUES** (`ALTER TABLE … ALTER COLUMN … SET MASK`)
- ⭐ Both are **SQL UDFs evaluated at query time**, **managed by the table owner**
- ⭐ **A row filter returns `FALSE` to EXCLUDE a row**
- ⭐ **One mask per column**; return type must **match or be castable** to the column type; masks **can take multiple columns** as input
- ⭐⭐ **`is_account_group_member()` = account groups (use this)** · **`is_member()` = workspace-local, legacy**
- **`session_user()`** returns the user's **email address**
- **Dynamic views** wrap a table with `CASE`/`WHERE` logic — ⭐ **don't also grant direct table access**
- Performance: ⭐ **simple UDFs, `CASE` over mapping tables, few arguments, SQL over Python, no error-throwing expressions** (use `try_divide`)
- ⚠️⭐⭐ **Type mismatches silently become `NULL` without ANSI mode → enable `spark.sql.ansi.enabled = true`**
- ⭐ **Cannot apply row filters/column masks to VIEWS**
- ⭐ **Time travel doesn't work with row-level security**; no clones on protected tables
- Requires **DBR 12.2 LTS+**; dedicated compute needs **serverless enforcement**
- ⭐ **Security is prioritized over query optimization**
- ⭐ **ABAC is the recommended alternative** — see `07-abac-policies.md`

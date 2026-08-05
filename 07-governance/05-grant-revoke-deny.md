# 7.5 — GRANT / REVOKE / DENY ⭐

> **Objective:** Configure access controls **using the UI and SQL** by applying **`GRANT`, `REVOKE`, and `DENY`** privileges to principals (users, groups, and service principals) at appropriate levels of the security hierarchy.

---

## ⚠️ Read this first: the DENY discrepancy

The exam objective names **`DENY`**. But the Databricks SQL reference states:

> "This statement applies **exclusively to the `hive_metastore` catalog and its objects**. **It is not supported by Unity Catalog.**"

⭐ **So: `DENY` exists in Databricks SQL, but only for the legacy Hive metastore — not Unity Catalog.**

**How to handle this on the exam:**
- Know **`DENY`'s syntax and semantics** (below) — the objective asks for it
- Know that **Unity Catalog uses `GRANT`/`REVOKE` only**
- If a question describes a **Unity Catalog** scenario and offers "use `DENY`" as an option, be suspicious — **removing access in UC means `REVOKE`**, or not granting in the first place

---

## `GRANT` ⭐

### Syntax

```sql
GRANT <privilege-type> ON <securable-type> <securable-name> TO <principal>
```

### The three-level example ⭐⭐

```sql
GRANT USE CATALOG  ON CATALOG main              TO `finance-team`;
GRANT USE SCHEMA   ON SCHEMA  main.default      TO `finance-team`;
GRANT CREATE TABLE ON SCHEMA  main.default      TO `finance-team`;
```

> ⭐⭐ **Note the pattern: you almost always need multiple grants at multiple levels.** A single `SELECT` grant is rarely sufficient — `USE CATALOG` and `USE SCHEMA` are prerequisites.

### More examples

```sql
GRANT SELECT   ON TABLE  main.sales.orders TO `analysts`;
GRANT MODIFY   ON TABLE  main.sales.orders TO `etl-service-principal`;
GRANT SELECT   ON SCHEMA main.sales        TO `analysts`;   -- inherited by all tables
GRANT EXECUTE  ON FUNCTION prod.ml_team.iris_model TO `ml-team-acme`;
GRANT BROWSE   ON CATALOG main             TO `account users`;
```

### Naming principals ⭐

| Principal type | How to reference |
|---|---|
| ⭐ **User** | **Email format** — in **backticks** if it contains special characters |
| ⭐ **Group** | Group name — **backticks** for special characters |
| ⭐ **Service principal** | ⭐ Its **`applicationId`** value |

```sql
GRANT SELECT ON TABLE t TO `alf@melmak.et`;      -- user
GRANT SELECT ON TABLE t TO `finance-team`;        -- group
GRANT SELECT ON TABLE t TO `1234abcd-...-5678`;   -- service principal (applicationId)
```

> ⭐ **Service principals are referenced by `applicationId`, not by a display name.**

---

## `REVOKE` ⭐

```sql
REVOKE <privilege-type> ON <securable-type> <securable-name> FROM <principal>
```

```sql
REVOKE SELECT ON TABLE main.sales.orders FROM `analysts`;
```

> ⭐ **"A `REVOKE` statement succeeds even if the specified privileges were not granted in the first place."** — it's idempotent, not an error.

---

## `DENY` ⚠️ (hive_metastore only)

```sql
DENY <privilege-types> ON <securable-object> TO <principal>
```

`privilege_types` can be **`ALL PRIVILEGES`** or specific privileges.

### Semantics ⭐

| Rule | Detail |
|---|---|
| ⭐ **Precedence** | "Denying a privilege **takes precedent over any explicit or implicit grant**" — denial wins over everything |
| ⭐ **Cascade** | Denying on a **schema** implicitly denies on **all schema objects**; denying at **catalog** level cascades to **all schemas** |
| ⭐ **How to undo** | ⭐⭐ **"To undo a `DENY` you `REVOKE` the same privilege from the principal"** |
| ⚠️ **Scope** | ⭐ **`hive_metastore` only — NOT supported by Unity Catalog** |

```sql
DENY   SELECT ON TABLE t TO `alf@melmak.et`;
REVOKE SELECT ON TABLE t FROM `alf@melmak.et`;   -- undoes the DENY
```

> ⭐⭐ **The counter-intuitive fact worth memorizing: you undo a `DENY` with `REVOKE`, not with `GRANT`.** `GRANT` won't override a `DENY` — denial takes precedence.

---

## Ownership transfer ⭐

```sql
ALTER <securable-type> <securable-name> OWNER TO <principal>
```

```sql
ALTER TABLE main.sales.orders OWNER TO `data-engineering`;
```

⚠️ **Restriction:**

> "Only a **metastore admin** can transfer ownership of a **view, function, or model** to **any** user."

**Regular owners** are limited to transferring to **their own username or groups they belong to**.

> ⭐ Recall the best practice (`03-security-hierarchy.md`): **assign ownership to groups**, not individuals.

---

## Who can grant ⭐

1. **The object owner**
2. **The catalog or schema owner**
3. **Users with the `MANAGE` privilege**
4. **Metastore admins**

---

## The UI path ⭐

The objective says "using **the UI and SQL**." The Catalog Explorer route:

1. Navigate to **Catalog**
2. Select the object
3. Open the **Permissions** tab
4. Click **Grant** / **Revoke**

---

## Inspecting grants

```sql
SHOW GRANTS ON TABLE main.sales.orders;
SHOW GRANTS `analysts` ON SCHEMA main.sales;
```

---

## Troubleshooting reflexes ⭐

| Symptom | Cause |
|---|---|
| ⭐ "Granted `SELECT` but user still gets permission denied" | ⭐ **Missing `USE CATALOG` and/or `USE SCHEMA`** |
| "User can't see the table exists" | Needs **`BROWSE`** (or `USE` privileges) |
| "Revoked but access persists" | Check for a **grant on a parent** object (inheritance) or **group membership** |
| "`GRANT` doesn't restore access" (hive_metastore) | ⭐ A **`DENY`** is in effect — **`REVOKE`** it |
| "User can query but not write" | Has `SELECT`, needs **`MODIFY`** |
| "Can't change a view definition despite `MANAGE`" | ⭐ **Requires ownership** |
| "Can't grant `MANAGE` via `ALL PRIVILEGES`" | ⭐ **`ALL PRIVILEGES` excludes `MANAGE`** — grant it explicitly |

---

## 🔑 Remember

- ⭐ **`GRANT <priv> ON <securable-type> <name> TO <principal>`**
- ⭐ **`REVOKE <priv> ON <securable-type> <name> FROM <principal>`**
- ⭐⭐ **You usually need three grants: `USE CATALOG` + `USE SCHEMA` + the actual privilege**
- ⭐ **`REVOKE` succeeds even if the privilege was never granted**
- Principals: **users by email · groups by name · service principals by `applicationId`** (backticks for special characters)
- ⚠️⭐ **`DENY` is `hive_metastore` ONLY — not supported by Unity Catalog**
- ⭐ **`DENY` takes precedence over any explicit or implicit grant** and **cascades downward**
- ⭐⭐ **Undo a `DENY` with `REVOKE`, not `GRANT`**
- ⭐ **`ALTER <type> <name> OWNER TO <principal>`**; only a **metastore admin** can transfer a **view/function/model** to any user
- Grantors: **owner · catalog/schema owner · `MANAGE` · metastore admin**
- UI path: **Catalog → object → Permissions tab → Grant/Revoke**
- **`SHOW GRANTS`** inspects current privileges

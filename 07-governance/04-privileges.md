# 7.4 — Privilege Types

> **Objective:** Configure access controls … applying **privileges** to principals at appropriate levels of the security hierarchy.

---

## Data access privileges ⭐

| Privilege | Grants |
|---|---|
| ⭐ **`SELECT`** | Query **tables, views, materialized views, or shares** |
| ⭐ **`MODIFY`** | **Insert, update, delete** data in tables |
| **`READ VOLUME`** / **`WRITE VOLUME`** | File operations **within volumes** |
| **`READ FILES`** / **`WRITE FILES`** | **Direct cloud storage** access |

> ⭐ **`SELECT` = read, `MODIFY` = write.** Volumes use `READ VOLUME`/`WRITE VOLUME`, *not* `SELECT`/`MODIFY` — a likely distractor.

---

## Usage (traversal) privileges ⭐⭐

| Privilege | Required to |
|---|---|
| ⭐ **`USE CATALOG`** | "Interact with **any object within a catalog**" |
| ⭐ **`USE SCHEMA`** | "Interact with **objects within a schema**" |
| ⭐ **`BROWSE`** | **Discover objects and view metadata** ⭐ **without `USE CATALOG`/`USE SCHEMA`** |

> ⭐⭐ **`USE CATALOG` and `USE SCHEMA` are prerequisites for everything.** Without them, even a valid `SELECT` grant fails.
>
> ⭐ **`BROWSE` is the exception** — it lets users *find* data (discovery/search) **without being able to read it**. Recommended for "All account users" at catalog level.

---

## Administrative privileges ⭐

| Privilege | Grants |
|---|---|
| ⭐ **`MANAGE`** | **Control privileges, transfer ownership, delete objects** |
| ⭐ **`ALL PRIVILEGES`** | All applicable capabilities ⚠️ **EXCEPT `MANAGE`, `EXTERNAL USE SCHEMA`, and `EXTERNAL USE LOCATION`** |

> ⭐⭐ **`ALL PRIVILEGES` does NOT include `MANAGE`.** The docs state this is deliberate — "to prevent unintended escalation." A very testable exception.
>
> ⭐ It also excludes the two **external use** privileges, which "must be explicitly granted to **prevent data exfiltration**."

---

## Creation privileges

`CREATE CATALOG` · `CREATE SCHEMA` · `CREATE TABLE` · `CREATE VOLUME` · `CREATE FUNCTION` · `CREATE MODEL` · **`CREATE EXTERNAL TABLE`** (on an external location)

> ⭐ Recall from Domain 3: **creating a *view* requires `CREATE TABLE`** on the schema — there's no separate `CREATE VIEW` privilege.

---

## Special privileges

| Privilege | Grants |
|---|---|
| **`APPLY TAG`** | Add/edit **tags** on objects — ⭐ relevant to **ABAC** (`07-abac-policies.md`) |
| **`EXECUTE`** | Invoke **functions** or load **models** |
| **`REFRESH`** | Update **materialized views** |
| **`REFERENCE SECRET`** | Reference secrets **without exposing values** |

> ⭐ Recall from Domain 3: non-admins need the **`REFRESH`** privilege to view a materialized view's pipeline.

---

## OpenSharing privileges

`CREATE SHARE` · `CREATE RECIPIENT` · `CREATE PROVIDER` · `SET SHARE PERMISSION` · `USE SHARE` · `USE RECIPIENT` · `USE PROVIDER` · `USE MARKETPLACE ASSETS`

> ⚠️ **Delta Sharing was removed from the May 2026 exam.** Know that these exist; don't invest study time here.

---

## Ownership ⭐

Ownership is **not a privilege** — it's a property of the object, and it outranks privileges.

| Owners can | Note |
|---|---|
| Grant and revoke privileges on the object | |
| Modify the object definition | ⭐ **Updating a view definition requires ownership — `MANAGE` alone is insufficient** (Domain 3) |
| Drop the object | |
| Transfer ownership | With limits (see `05-grant-revoke-deny.md`) |

---

## Who can grant privileges ⭐

Privileges can be granted by:

1. ⭐ **The object owner**
2. ⭐ **The catalog or schema owner** (the containing object's owner)
3. ⭐ **Users with the `MANAGE` privilege**
4. ⭐ **Metastore admins**

---

## Quick reference by task

| To let someone… | Grant |
|---|---|
| Read a table | ⭐ `USE CATALOG` + `USE SCHEMA` + **`SELECT`** |
| Write to a table | `USE CATALOG` + `USE SCHEMA` + **`MODIFY`** |
| Read files in a volume | `USE CATALOG` + `USE SCHEMA` + **`READ VOLUME`** |
| Create a table | `USE CATALOG` + `USE SCHEMA` + **`CREATE TABLE`** |
| Create an **external** table | Above **+ `CREATE EXTERNAL TABLE` on the external location** |
| Create a **view** | `USE CATALOG` + `USE SCHEMA` + **`CREATE TABLE`** + `SELECT` on sources |
| Find data without reading it | ⭐ **`BROWSE`** |
| Run a function / load a model | **`EXECUTE`** |
| Refresh a materialized view | **`REFRESH`** |
| Tag objects (for ABAC) | **`APPLY TAG`** |
| Manage others' access | ⭐ **`MANAGE`** (⚠️ *not* included in `ALL PRIVILEGES`) |

---

## 🔑 Remember

- ⭐ **`SELECT` = read · `MODIFY` = write**
- ⭐ Volumes use **`READ VOLUME`/`WRITE VOLUME`**, not SELECT/MODIFY
- ⭐⭐ **`USE CATALOG` + `USE SCHEMA` are prerequisites for everything**
- ⭐ **`BROWSE` = discover metadata WITHOUT `USE CATALOG`/`USE SCHEMA`** and without data access
- ⭐⭐ **`ALL PRIVILEGES` EXCLUDES `MANAGE`** (and `EXTERNAL USE SCHEMA` / `EXTERNAL USE LOCATION`)
- ⭐ **`MANAGE`** = control privileges, transfer ownership, delete objects
- **External use privileges must be explicitly granted** — data-exfiltration guard
- ⭐ **Creating a view needs `CREATE TABLE`** (there's no `CREATE VIEW` privilege)
- **`CREATE EXTERNAL TABLE`** is granted on the **external location**
- **`APPLY TAG`** (ABAC) · **`EXECUTE`** (functions/models) · **`REFRESH`** (materialized views) · **`REFERENCE SECRET`**
- ⭐ **Ownership > privileges** — updating a view definition needs ownership
- ⭐ Grantors: **object owner · catalog/schema owner · `MANAGE` holders · metastore admins**

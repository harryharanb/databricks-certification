# 7.3 — Security Hierarchy & Principals

> **Objective:** Configure access controls … applying privileges to **principals (users, groups, and service principals)** at **appropriate levels of the security hierarchy**.

---

## The securable object hierarchy ⭐

```
1. METASTORE            (top level)
     │
2.   ├── CATALOG
     │     │
3.   │     └── SCHEMA
     │           │
4.   │           └── DATA OBJECTS
     │                 tables · views · volumes · functions
     │                 models · features · secrets
     │
5.   └── EXTERNAL OBJECTS
           external locations · storage credentials · connections
```

> Note that **external locations, storage credentials, and connections hang off the metastore**, not off a catalog. Same as Domain 1's object model — this is the *security* view of it.

---

## Privilege inheritance ⭐⭐

> "Privilege inheritance allows granting privileges at **container levels** that **automatically apply to current and future child objects**."
>
> Example: granting **`SELECT` on a schema** grants `SELECT` on **all current and future tables** within that schema.

```
GRANT SELECT ON SCHEMA main.sales TO `analysts`
        │
        ├──→ table  main.sales.orders      ✅ inherited
        ├──→ table  main.sales.customers   ✅ inherited
        └──→ (any table created LATER)     ✅ inherited automatically
```

⭐ **Inheritance flows downward only.** A grant at the table level does not confer anything at the schema level.

### ⭐ The `USE` prerequisite chain

Inheritance alone isn't enough — you also need traversal rights:

| Privilege | Required to… |
|---|---|
| ⭐ **`USE CATALOG`** | "Interact with **any object within a catalog**" |
| ⭐ **`USE SCHEMA`** | "Interact with **objects within a schema**" |

> ⭐⭐ **The single most common practical mistake:** granting `SELECT` on a table and nothing else. The user still can't read it. You need the full chain:

```sql
GRANT USE CATALOG ON CATALOG main            TO `analysts`;
GRANT USE SCHEMA  ON SCHEMA  main.sales      TO `analysts`;
GRANT SELECT      ON TABLE   main.sales.orders TO `analysts`;
```

**Three grants, three levels.** If a scenario says "the user was granted SELECT but still gets a permission error," the answer is the **missing `USE CATALOG` / `USE SCHEMA`**.

---

## Principals ⭐

Three identity types:

| Identity | Definition |
|---|---|
| ⭐ **Users** | "User identities recognized by Databricks and **represented by email addresses**" |
| ⭐ **Service principals** | "Identities for use with **jobs, automated tools, and systems** such as scripts, apps, and CI/CD platforms" — referenced by ⭐ **`applicationId`** |
| ⭐ **Groups** | "A collection of identities used by admins to **manage group access** to workspaces, data, and other securable objects" |

### Scale limits

| Scope | Limit |
|---|---|
| **Account level** | **10,000** combined users + service principals · **5,000** groups |
| **Each workspace** | **10,000** combined users + service principals · **5,000** groups |

---

## Account-level vs. workspace-level identities ⭐

| | Managed |
|---|---|
| **Account-level identities** | Centrally, and **assignable to multiple workspaces** |
| **Workspace-level access** | Account or workspace admins assign account identities to specific workspaces |

### Identity federation ⭐

> "Databricks enables identity federation **by default for all new workspaces**, and **you cannot disable it**."

With federation on, workspace admins **select from account-level identities** when adding users or groups.

### Group types ⭐

| Type | Scope |
|---|---|
| ⭐ **Account groups** *(standard)* | Managed at the **account level**, assigned across workspaces |
| ⚠️ **Workspace-local groups** *(legacy)* | Created only in **non-federation-enabled** workspaces; **restricted to that workspace** and **not added to the account** |

> ⭐ **This distinction drives the function choice in dynamic views:** `is_account_group_member()` checks **account groups** (the modern, correct one); `is_member()` checks **workspace-local groups** (legacy). See `06-row-column-security.md`.

---

## Admin roles ⭐

| Role | Scope |
|---|---|
| **Account admin** | Account-wide |
| **Workspace admin** | A single workspace |
| **Metastore admin** | ⭐ **Optional and discretionary** — assign only when your governance model needs it |

> Docs guidance: understand the distinctions between account admins, workspace admins, and metastore admins **before delegating**.

---

## Best practices ⭐

From the official Unity Catalog best-practices page:

| Practice | Detail |
|---|---|
| **Organization** | "Organize data and AI objects into catalogs and schemas that **reflect organizational divisions and projects**." ⭐ **Catalogs are the primary isolation unit** — align to teams, environments (dev/test/prod), or business units |
| ⭐ **Groups over users** | "**Avoid direct grants to users whenever possible.**" Manage groups via your **identity provider**, not manually in Databricks |
| ⭐ **Group ownership** | Assign **object ownership to groups** for production; individual creators should reassign ownership to the appropriate group |
| **`BROWSE`** | Enables **metadata discovery without data access** — recommended for "**All account users**" at catalog level |
| **`MANAGE`** | Delegates ownership capabilities — ⭐ **assign sparingly** |
| ⭐ **`MODIFY` on production** | "Reserve `MODIFY` access to production tables **exclusively for service principals**, not users" |
| **`ALL PRIVILEGES`** | **Limit** its assignment |
| **Least privilege** | Grant `USE CATALOG`/`USE SCHEMA` "**only to users who should be able to view data**" |

> ⭐ **Two best practices likely to appear as exam answers:** *grant to groups, not users*, and *production write access belongs to service principals*.

---

## 🔑 Remember

- Hierarchy: ⭐ **metastore → catalog → schema → data objects**; external locations/credentials/connections sit at the **metastore** level
- ⭐⭐ **Privileges inherit DOWNWARD** — a schema grant covers **current and future** tables
- ⭐⭐ **`USE CATALOG` + `USE SCHEMA` + `SELECT`** — all three needed; missing `USE` is the classic "granted but still denied" cause
- **`USE CATALOG`** = interact with anything in a catalog · **`USE SCHEMA`** = anything in a schema
- Three principals: ⭐ **users (email) · service principals (`applicationId`) · groups**
- Limits: **10,000 users+SPs, 5,000 groups** per account and per workspace
- ⭐ **Identity federation is on by default for new workspaces and can't be disabled**
- ⭐ **Account groups (standard) vs. workspace-local groups (legacy)** — drives `is_account_group_member()` vs. `is_member()`
- **Metastore admin is optional**
- ⭐ **Grant to GROUPS, not users**; assign **ownership to groups**
- ⭐ **`MODIFY` on production tables → service principals only**
- **`BROWSE`** = discover metadata without data access
- **Catalogs are the primary isolation unit** (align to team / environment / business unit)

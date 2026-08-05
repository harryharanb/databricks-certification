# 1.4 — Unity Catalog

> **Objective:** Understand the core components of the Databricks Data Intelligence Platform, such as its architecture, Delta Lake, and **Unity Catalog**.
>
> Source: [Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)
>
> ⚠️ This file covers UC as a *platform component* (Domain 1). Grants, masking, row-level security, and ABAC are Domain 7 (15%) → `../07-governance/`.

---

## What Unity Catalog is

"The **unified governance layer for data and AI** built into Databricks."

When activated in a workspace, it automatically:
- Enforces **access controls**
- Monitors **data lineage**
- **Logs activity** across all data and AI interactions

**Automatically enabled for workspaces created after November 8, 2023.**

---

## Object model

```
METASTORE  ← top level
│   also directly contains:
│     • storage credentials
│     • external locations
│     • connections
│     • shares
│
└── CATALOG
     └── SCHEMA
          └── OBJECTS
               • tables      (managed or external)
               • volumes     (managed or external)
               • views
               • functions
               • models
               • services    (model services, MCP services)
```

### Three-level namespace

```
catalog.schema.object
```

> Every reference to data in Unity Catalog is three levels deep. This is the single most-quoted UC fact.

---

## Managed vs. external assets

| Asset type | Unity Catalog controls |
|---|---|
| **Managed** | Governance **and** the underlying **file storage** |
| **External** | **Governance only** — data stays where it is |

**Tables and volumes** can each be either managed or external.

---

## Securable objects & privilege inheritance

- Every asset is a **securable object** — an entity on which admins grant permissions
- Permissions are granted to **users, service principals, or groups**
- **Permissions cascade through the hierarchy** — a grant at the catalog level is inherited by its schemas and their tables

This enables structured access control at multiple levels rather than table-by-table administration.

---

## Core capabilities

| Capability | Detail |
|---|---|
| **Access control** | Privileges, **attribute-based (ABAC) policies**, **row filters / column masks**, workspace bindings |
| **Discovery** | **Catalog Explorer** for browsing and managing assets |
| **Lineage** | Automated flow mapping across the data **and AI** ecosystem |
| **Auditing** | Complete activity logs via **system tables** |
| **Data classification** | Automated **sensitive data tagging** |
| **Quality monitoring** | Built-in profiling and anomaly detection |
| **Data sharing** | Cross-organization sharing via the **Open Sharing** protocol |
| **AI governance** | Management of AI assets and traffic |

---

## 🔑 Remember

- UC governs **data AND AI** — not just tables
- Hierarchy: **metastore → catalog → schema → object**
- **Three-level namespace: `catalog.schema.object`**
- The **metastore** (not the catalog) holds **storage credentials, external locations, connections, and shares**
- Governable objects: **tables, volumes, views, functions, models, services**
- **Managed = UC governs data + storage** · **External = UC governs metadata only**
- **Both tables and volumes** can be managed or external
- Privileges are granted to **users, service principals, groups** — and **inherit downward**
- Auto-enabled for workspaces created after **November 8, 2023**
- Auditing happens via **system tables**
- Metastore governance is an **account-level** concern (see `01-architecture.md`)
- **Serverless compute requires Unity Catalog** — legacy non-UC workspaces must upgrade

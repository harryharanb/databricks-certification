# 7.7 — Unity Catalog ABAC Policies ⭐

> **Objective:** Understand **Unity Catalog ABAC policies** to **centrally control row-level filtering and column masking** for sensitive data.

ABAC gets its **own objective**, separate from row filters/column masks — Databricks clearly wants you to know the difference.

---

## What ABAC is

**Attribute-Based Access Control** — an access model where authorization decisions depend on evaluating **"attributes associated with securable objects."** Those attributes are expressed through **governed tags** and drive policy enforcement.

```
              GOVERNED TAG:  pii = true
                     │
     ┌───────────────┼───────────────┐
     ▼               ▼               ▼
  table.email    table.ssn      table.phone
     │               │               │
     └───────────────┴───────────────┘
                     │
            ONE POLICY masks them all
```

---

## Core mechanisms ⭐

| Mechanism | Role |
|---|---|
| ⭐ **Governed tags** | Attributes "used in **policy conditions** to identify **which data a policy should protect**" |
| ⭐ **Policies** | "Attached at a level in the Unity Catalog hierarchy, such as a **catalog, schema, or table**, and are **evaluated dynamically**" |

> ⭐ **A single policy can enforce consistent rules across entire organizational units.** That's the whole value proposition: tag once, protect everywhere.

Tagging objects requires the **`APPLY TAG`** privilege (`04-privileges.md`).

---

## Policy types ⭐

ABAC supports three:

| Policy type | Effect |
|---|---|
| ⭐ **Row filter policies** | **Restrict data rows** based on attribute conditions |
| ⭐ **Column mask policies** | **Redact or transform column values** dynamically |
| **GRANT policies** *(Beta)* | Dynamic privilege grants — ⚠️ **currently limited to `EXECUTE` permissions on models** |

> The objective names exactly the first two: "**row-level filtering and column masking**."

---

## Scope & evaluation ⭐

- Policies apply to ⭐ **tables, materialized views, and streaming tables**
- ⭐ **Evaluated at query time**
- ⭐ **Automatically activate when a securable object matches the targeted attributes**

> ⭐ **"Automatically" is the key word.** A newly created table that carries the tag is protected **without anyone touching it** — that's the central difference from table-level filters, which must be bound table by table.

---

## ABAC vs. table-level row filters & column masks ⭐⭐

| | **Table-level filters/masks** | **ABAC policies** |
|---|---|---|
| **Bound to** | ⭐ **One table at a time** | ⭐ **Catalog, schema, or table** |
| **Applies to new tables?** | ❌ **No — must be bound manually** | ⭐ **Yes — automatically, if tagged** |
| **Managed by** | ⭐ **The table owner** | ⭐ **Admins, centrally** |
| **Selection basis** | The specific table you bind it to | ⭐ **Governed tags (attributes)** |
| **Performance** | UDF per table | ⭐ **"Better performance optimization than table-level UDFs"** |
| **Databricks' stance** | Supported | ⭐⭐ **Recommended** |

The docs list ABAC's advantages explicitly:

- ⭐ **Attach at catalog or schema level**
- ⭐ **Apply automatically based on governed tags**
- ⭐ **Managed centrally by admins rather than individual table owners**
- ⭐ **Better performance optimization than table-level UDFs**

> ⭐⭐ **The exam framing to expect:** *"Sensitive columns are spread across many tables in a catalog and new tables are added regularly. How do you consistently mask them?"* → **ABAC policies with governed tags** — not per-table column masks, which don't scale and don't cover new tables.

---

## Choosing between the three mechanisms ⭐

| Scenario | Mechanism |
|---|---|
| ⭐ **Consistent rules across many tables / a whole catalog or schema** | ⭐ **ABAC policies** |
| ⭐ **New tables must be protected automatically** | ⭐ **ABAC policies** |
| ⭐ **Central admin control rather than per-table-owner control** | ⭐ **ABAC policies** |
| **Sensitive data identified by classification/tags** | ⭐ **ABAC policies** |
| **One specific table needs a bespoke rule** | **Row filter / column mask** |
| **Sharing curated or transformed data** | **Dynamic view** |
| **Logic must live in the query definition itself** | **Dynamic view** |

---

## ⚠️ Requirements & limitations

The docs note that **compute requirements and policy quotas exist**, with current limitations around:

- ⭐ **View support**
- **Conflict resolution** between policies

> Consistent with table-level filters and masks, which also **cannot be applied to views** (`06-row-column-security.md`).

---

## How it fits with Unity Catalog governance

ABAC builds on capabilities covered in Domain 1:

- ⭐ **Data classification** — automated sensitive-data tagging feeds the governed tags ABAC keys off
- **Auditing** via system tables records policy-affected access
- **Lineage** shows where tagged data flows

> ⭐ The intended workflow: **classify/tag sensitive data → write one ABAC policy → protection propagates automatically**, including to tables that don't exist yet.

---

## 🔑 Remember

- ⭐ **ABAC = Attribute-Based Access Control**, driven by ⭐ **governed tags**
- ⭐ Tags are "used in **policy conditions** to identify **which data a policy should protect**"
- ⭐ Policies attach at **catalog, schema, or table** level and are **evaluated dynamically at query time**
- ⭐ Three policy types: **row filter · column mask · GRANT (Beta, `EXECUTE` on models only)**
- ⭐ Applies to **tables, materialized views, and streaming tables**
- ⭐⭐ **Policies activate AUTOMATICALLY when an object matches the tag** — including **new** tables
- ⭐⭐ **ABAC advantages: catalog/schema level · automatic via tags · centrally admin-managed · better performance than table-level UDFs**
- ⭐⭐ **ABAC is what Databricks RECOMMENDS** over table-level row filters/column masks
- ⭐ Table-level filters/masks are **per-table and owner-managed**; ABAC is **cross-cutting and admin-managed**
- Tagging requires the **`APPLY TAG`** privilege
- ⚠️ **Limitations around view support and policy conflict resolution**; compute requirements and quotas apply

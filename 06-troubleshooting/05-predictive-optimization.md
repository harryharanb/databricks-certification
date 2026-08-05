# 6.5 — Predictive Optimization ⭐

> **Objective:** Understand the features of Liquid Clustering and **predictive optimization**.

---

## What it does ⭐⭐

> Predictive optimization ⭐ "**automatically runs `OPTIMIZE`, `VACUUM`, and `ANALYZE` on Unity Catalog managed tables**." It ⭐ "**identifies tables that would benefit from maintenance operations and queues those operations to run**."

**The point:** table maintenance without manual jobs, cron schedules, or someone remembering to run `VACUUM`.

---

## The three operations ⭐⭐

| Operation | What it does |
|---|---|
| ⭐ **`OPTIMIZE`** | **Triggers incremental clustering** for enabled tables and **improves query performance by optimizing file sizes** (compacting small files) |
| ⭐ **`VACUUM`** | **Reduces storage costs** by deleting **unreferenced data files**; also cleans up **unreachable Iceberg metadata files** on tables with Iceberg reads enabled |
| ⭐ **`ANALYZE`** | **Scans tables and collects statistics** to enhance query performance |

> ⭐⭐ **Memorize the trio: OPTIMIZE (file sizes/clustering) · VACUUM (storage cost) · ANALYZE (statistics).**

⚠️ **Important exception:** ⭐ **`OPTIMIZE` does NOT run `ZORDER`** when executed by predictive optimization.

---

## Which tables it applies to ⭐⭐

| Applies to | Does NOT apply to |
|---|---|
| ⭐ **Unity Catalog MANAGED tables** (Delta Lake **and** Iceberg) | ⭐ **External tables** |
| | **Tables loaded as OpenSharing recipients** |

> ⭐⭐ **This is the single most testable fact here — and it's a major reason Databricks recommends managed tables** (Domain 7). External tables get **no** automatic maintenance; you run `OPTIMIZE` and `VACUUM` yourself.

---

## Default status ⭐

> ⭐ "Predictive optimization is **enabled by default for accounts created on or after November 11, 2024**."

Existing accounts are receiving a **gradual rollout**, expected to complete by **August 2026**.

---

## Enabling & disabling ⭐

Configurable at **four levels**, each requiring specific authority:

| Level | Who can change it |
|---|---|
| **Account** | ⭐ **Admin only** |
| **Catalog** | Catalog owner or **`MANAGE`** privilege |
| **Schema** | Schema owner or **`MANAGE`** privilege |
| **Table** | Table owner or **`MANAGE`** privilege |

> ⭐ **Tables inherit settings from parent objects unless explicitly overridden** — the same inheritance model as Unity Catalog privileges (Domain 7).

---

## Requirements ⭐

| Requirement | Detail |
|---|---|
| ⭐ **Plan** | **Premium plan or above**, on supported regions |
| ⭐ **Compute** | **SQL warehouses or DBR 12.2 LTS or newer** |
| ⭐ **Tables** | **Unity Catalog managed tables only** |

---

## Cost ⭐

> Operations use ⭐ **serverless compute for jobs**, billed through the ⭐ **serverless jobs SKU** — ⭐ **separate from typical workspace compute charges**.

> ⭐ Same pattern as materialized views and streaming tables (Domains 2 and 3): **Databricks-managed background work runs on serverless and is billed separately from your clusters.**

---

## How it connects to liquid clustering ⭐⭐

```
CLUSTER BY AUTO                    PREDICTIVE OPTIMIZATION
 (liquid clustering)                (automatic maintenance)
        │                                    │
        └────────────────┬───────────────────┘
                         │
        AUTO uses predictive optimization to
        CHOOSE and ADAPT clustering keys from
        query patterns — and predictive optimization
        runs the OPTIMIZE that applies them
```

> ⭐⭐ **Objective 4 names both features together for a reason.** `CLUSTER BY AUTO` **depends on** predictive optimization; predictive optimization **runs the `OPTIMIZE`** that performs incremental clustering.

---

## What you'd otherwise do manually

| Without predictive optimization | Cost of neglect |
|---|---|
| Schedule an `OPTIMIZE` job | **Small-file problem** → slow queries |
| Schedule a `VACUUM` job | **Storage costs grow** with obsolete files |
| Run `ANALYZE` for statistics | **Poor query plans** (no cost-based optimization) |

> ⭐ **Exam framing:** "how do you keep table performance and storage costs under control without maintenance jobs?" → **predictive optimization on Unity Catalog managed tables**.

---

## 🔑 Remember

- ⭐⭐ Predictive optimization automatically runs ⭐ **`OPTIMIZE`, `VACUUM`, and `ANALYZE`**
- ⭐ It **identifies tables that would benefit** and **queues** the operations
- ⭐ **`OPTIMIZE`** = file sizes + **incremental clustering** · **`VACUUM`** = storage cost / unreferenced files · **`ANALYZE`** = statistics
- ⚠️ ⭐ **`OPTIMIZE` does NOT run `ZORDER`** under predictive optimization
- ⭐⭐ **Unity Catalog MANAGED tables only (Delta and Iceberg)** — ⭐ **NOT external tables**, not OpenSharing recipient tables
- ⭐ **Enabled by default for accounts created on or after November 11, 2024**; gradual rollout to existing accounts through **August 2026**
- ⭐ Configurable at **account (admin) · catalog · schema · table**; **inherited from parents unless overridden**
- ⭐ Requires **Premium plan or above**, and **SQL warehouses or DBR 12.2 LTS+**
- ⭐ Runs on **serverless compute**, billed via the **serverless jobs SKU**, **separate from workspace compute**
- ⭐⭐ **`CLUSTER BY AUTO` uses predictive optimization** to select and adapt clustering keys

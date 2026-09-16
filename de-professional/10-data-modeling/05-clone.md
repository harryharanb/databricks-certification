# 10.5 — Delta `CLONE` — shallow vs. deep ⭐⭐

> **Objective** *(from sample question 8)*: "Apply Delta Lake clone to learn how **shallow and deep clones interact with source/target tables**."
>
> Source: [Clone a table on Databricks](https://docs.databricks.com/aws/en/delta/clone)

⚠️ The Associate notes mention `CLONE` **only as a materialized-view limitation** ("`CLONE` operations not supported"). This is new material.

---

## The two clone types ⭐⭐

| | **DEEP CLONE** *(default)* | **SHALLOW CLONE** |
|---|---|---|
| **Copies** | ⭐ **Data AND metadata** | ⭐ **Metadata only** |
| **Data files** | Physically copied | ⭐ **Not copied** — references the source's files |
| **Cost** | Full storage + compute | ⭐ Minimal |
| **Independent of source?** | ⭐ **Yes** — source can be deleted | ⭐ **No** — depends on source files |
| **Stream / `COPY INTO` metadata** | ✅ Copied | ❌ |

```sql
CREATE TABLE target CLONE source;                              -- DEEP (default)
CREATE TABLE target DEEP CLONE source;                         -- explicit
CREATE TABLE target SHALLOW CLONE source;                      -- metadata only
CREATE TABLE target SHALLOW CLONE source VERSION AS OF 5;      -- at a version
CREATE TABLE target SHALLOW CLONE source TIMESTAMP AS OF '2026-01-01';
```

⭐ **`CLONE` with no qualifier means DEEP.** Easy to write a full-copy accidentally.

---

## What gets copied — and what doesn't ⭐

**Both** clone types preserve:

- schema · partitioning · invariants · nullability · `TBLPROPERTIES`

**Deep clone additionally** copies:

- ⭐ **stream metadata** and **`COPY INTO` metadata**

⚠️ **Neither** copies:

| Not copied | Consequence |
|---|---|
| ⭐ **Delta Lake history** | The clone starts fresh — no time travel back through the source's versions |
| **Table description** | Re-add your `COMMENT` |
| **User-defined commit metadata** | Lost |
| ⭐ **Unity Catalog tags** | ⚠️ **Governance tags don't follow the clone** — an ABAC policy keyed on tags won't apply |

> ⭐⭐ **The UC tags omission has a real governance consequence.** If sensitive columns are protected by ABAC policies keyed on governed tags (Associate Domain 7), **cloning produces an unprotected copy**. Re-tag deliberately.

⭐ **Stream metadata being deep-only matters too:** deep-clone a table that a stream reads from and the clone carries checkpoint-relevant state; shallow-clone it and it doesn't.

---

## ⚠️ The shallow clone trap

Shallow clones **reference the source's data files**. So:

> "If you run `VACUUM` on the source table, clients can no longer read those data files and this raises a **`FileNotFoundException`**."

```
   SOURCE TABLE                 SHALLOW CLONE
   ────────────                 ─────────────
   data files  ◄──────────────  metadata only
        │                            │
        │                            │
   VACUUM source                     │
        │                            ▼
        └──────► files gone ──► FileNotFoundException
```

**Recovery:** re-clone with the `replace` option. There is no repair — the clone's data is simply gone.

⚠️ **This is a live production hazard, not a theoretical one.** Predictive optimization runs `VACUUM` automatically on managed tables (Associate Domain 6), so a shallow clone of a managed table can break **without anyone running anything manually**.

---

## Use cases ⭐

| Use case | Clone type | Why |
|---|---|---|
| **Data archiving** — preserve production state at a point in time | ⭐ **Deep** | Must survive independently of the source |
| **ML reproducibility** — pin the dataset a model trained on | ⭐ **Deep** | The training set must not vanish |
| **Experimentation** — test destructive changes on production data | ⭐ **Shallow** | Cheap, disposable, no data copied |
| **Property customization** — different retention from the source | Either | `TBLPROPERTIES` are copied, then overridden |

⭐ **The heuristic: shallow for short-lived experiments, deep for anything that must outlive the source.**

---

## ⚠️ Sample question 8 — when *not* to clone `[OFFICIAL]`

> *The marketing team wants to share data in an aggregate table with the sales organization, but the field names used by the teams do not match, and a number of marketing-specific fields have not been approved for the sales organization.*
>
> **Which solution addresses the situation while emphasizing simplicity?**
>
> ⭐ **Answer: A — create a VIEW on the marketing table selecting only the approved fields, aliasing names to the sales convention.**

Why the alternatives lose:

| Option | Why it's worse |
|---|---|
| **B — `DEEP CLONE` to a new table with the required schema** | Duplicates the data, and the clone **goes stale immediately**. Nothing keeps it in sync |
| **C — CTAS + a production job to propagate changes** | A whole pipeline to maintain for something a view does for free |
| **D — parallel table write in the existing pipeline** | Two writes to keep consistent; more failure modes |

> ⭐⭐ **The lesson generalises: `CLONE` copies a *point in time*. When the requirement is "show them a filtered/renamed version of live data", the answer is a VIEW.** Clone is for snapshots, not for projections.

---

## Clone vs. the alternatives

| Need | Use |
|---|---|
| A **point-in-time snapshot** that outlives the source | ⭐ **Deep clone** |
| A **cheap sandbox** over production data | ⭐ **Shallow clone** |
| A **filtered / renamed live projection** | ⭐ **View** — *not a clone* |
| **Row/column restrictions per audience** | **Dynamic view** or **row filters / column masks** |
| Give data to **another organisation** | **Delta Sharing** → [`../04-sharing-federation/02-d2d-vs-d2o.md`](../04-sharing-federation/02-d2d-vs-d2o.md) |
| **Query external data in place** | **Lakehouse Federation** |

---

## 🔑 Remember

- ⭐⭐ **DEEP = data + metadata, independent. SHALLOW = metadata only, depends on the source's files.**
- ⭐ **Bare `CLONE` means DEEP** — the expensive one is the default
- Both preserve **schema, partitioning, invariants, nullability, `TBLPROPERTIES`**
- ⭐ **Deep additionally copies stream and `COPY INTO` metadata**
- ⚠️ **Neither copies: Delta history, table description, commit metadata, or Unity Catalog tags**
- ⭐⭐ **UC tags not copying means ABAC protections do not follow a clone** — re-tag deliberately
- ⚠️⭐ **`VACUUM` on the source breaks a shallow clone** → `FileNotFoundException`; recover only by re-cloning with `replace`
- ⚠️ Predictive optimization **runs `VACUUM` automatically** on managed tables — shallow clones can break unattended
- Syntax supports **`VERSION AS OF`** and **`TIMESTAMP AS OF`**
- Deep for **archiving and ML reproducibility**; shallow for **experimentation**
- ⭐⭐ **For a filtered or renamed view of *live* data, use a VIEW — not a clone** (sample Q8)

---

## Going deeper

> 📎 **Deep clone as the data-replication primitive for cross-region disaster
> recovery** — why shallow clone is disqualified, what else has to replicate
> alongside the data, and DR prep time vs. the actual failover sequence →
> [`../../deep-dives/06-disaster-recovery.md`](../../deep-dives/06-disaster-recovery.md)
>
> Not required for the exam — the exam-relevant facts are all above.

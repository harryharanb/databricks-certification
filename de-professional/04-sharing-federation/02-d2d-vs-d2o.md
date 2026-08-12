# 4.2 — D2D vs. D2O ⭐

> **Objectives:** "…using Databricks to Databricks Sharing (**D2D**) or to external platforms using the **open sharing protocol (D2O)**." · "Use Delta Share to share **live data from Lakehouse to any computing platform**."
>
> Source: [OpenSharing](https://docs.databricks.com/aws/en/delta-sharing/)

**The most testable comparison in §4.** The two models differ in authentication, in what can be shared, and in what governance you keep.

---

## Side by side ⭐⭐

| | **D2D** — Databricks-to-Databricks | **D2O** — Databricks-to-Open |
|---|---|---|
| **Recipient needs** | ⭐ A **Unity Catalog–enabled workspace** | ⭐ **Nothing** — any platform |
| **Recipient location** | Different **account or region** | Anywhere |
| **Authentication** | ⭐ **None to manage** — Databricks verifies identity | ⭐ **Bearer token** or **OIDC federation** |
| **Tabular data** | ✅ | ✅ |
| ⭐ **Notebooks** | ✅ | ❌ |
| ⭐ **Volumes** | ✅ | ❌ |
| ⭐ **Models** | ✅ | ❌ |
| ⭐ **Dynamic views** (row/column restrictions) | ✅ | ❌ |
| **Recipient tools** | Databricks | Spark, **Pandas**, **Power BI**, Databricks |

> ⭐⭐ **The one-line rule: if the recipient is on Databricks, use D2D — you get more asset types, finer-grained control, and no tokens to manage. D2O is the fallback for everyone else.**

---

## D2D — Databricks-to-Databricks

For recipients with UC-enabled workspaces, **across different accounts or regions**.

### What you gain over D2O

| Advantage | Why it matters |
|---|---|
| ⭐ **No token management** | Identity is verified through the Databricks platform. Nothing to issue, rotate, or leak |
| ⭐ **Non-tabular assets** | **Notebooks, volumes, and models** — not just tables |
| ⭐ **Dynamic views** | Row- and column-level restrictions **on the shared data** |

⭐ **The dynamic view capability is the sharpest differentiator.** With D2D you can share one table and have different recipients see different rows and columns — the same `is_account_group_member()` pattern from Associate Domain 7, applied across an organisational boundary. D2O has no equivalent: a recipient gets the table as-is.

> See [`../../de-associate/07-governance/06-row-column-security.md`](../../de-associate/07-governance/06-row-column-security.md) for how dynamic views work.

---

## D2O — Databricks-to-Open

> "Enables providers to share **tabular data** with any user on **any computing platform**."

This is what the objective means by *"share live data from Lakehouse to any computing platform"*.

### Authentication — two options ⭐

| Method | Detail |
|---|---|
| ⭐ **Bearer token** | A **long-lived credential**, shared securely with the recipient |
| ⭐ **OIDC federation** | **Short-lived OAuth tokens** exchanged for JWT credentials |

⭐ **Prefer OIDC federation.** It's the same reasoning as the auth deep dive: short-lived, exchanged tokens beat long-lived bearer credentials that must be transmitted, stored, and rotated. A leaked bearer token is valid until someone notices.

> Related: [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md)

### What recipients use

Recipients read the share through **Apache Spark, Pandas, Power BI, or Databricks** — no Unity Catalog access required. That's the point: the open protocol means the recipient's stack is their business.

⚠️ **D2O is tabular only.** No notebooks, no volumes, no models, no dynamic views.

---

## Choosing

```
Is the recipient on Databricks with Unity Catalog?
│
├─ YES → D2D
│         no tokens · notebooks/volumes/models
│         dynamic views for row/column control
│
└─ NO  → D2O
          │
          ├─ Can they do OIDC?  → ⭐ OIDC federation (short-lived)
          └─ No                 → bearer token (long-lived, guard it)
          │
          └─ ⚠️ tabular data only
```

| Scenario | Answer |
|---|---|
| Partner org runs Databricks in another region | ⭐ **D2D** |
| Share a curated table with a Power BI shop | **D2O** |
| Recipient must see only their own rows | ⭐ **D2D** (dynamic views) |
| Share a notebook and a model alongside tables | ⭐ **D2D** |
| Recipient uses Pandas, no Databricks at all | **D2O** |
| Minimise credential handling | ⭐ **D2D**, or D2O with **OIDC** |
| Internal cross-account sharing | ⭐ **D2D** |

---

## 🔑 Remember

- ⭐⭐ **D2D when the recipient is on Databricks; D2O for everyone else**
- **D2D:** ⭐ **no token management** — Databricks verifies identity
- **D2D only:** ⭐ **notebooks, volumes, models, and dynamic views**
- **D2O:** any platform, **tabular data only**
- **D2O auth:** ⭐ **bearer token (long-lived)** or ⭐ **OIDC federation (short-lived)** — prefer OIDC
- D2O recipients use **Spark, Pandas, Power BI, or Databricks** — **no Unity Catalog needed**
- D2D works **across accounts and regions**
- ⭐ **Dynamic views on a share** are the finest-grained control available, and are **D2D only**

# 1.1 — Platform Architecture

> **Objective:** Understand the core components of the Databricks Data Intelligence Platform, such as its architecture, Delta Lake, and Unity Catalog.
>
> Sources: [Architecture](https://docs.databricks.com/aws/en/getting-started/architecture) · [High-level architecture](https://docs.databricks.com/aws/en/getting-started/high-level-architecture)

---

## Account vs. workspace

| | Scope |
|---|---|
| **Account** | Top-level organizational construct. Manages **identity & access, workspace administration, metastore governance, and billing** — across multiple workspaces and regions. |
| **Workspace** | Collaboration environment where users execute compute workloads: data ingestion, exploration, ML training. |

A single account can hold many workspaces, in many regions. Billing and the Unity Catalog metastore are **account-level** concerns, not workspace-level.

---

## Control plane vs. compute plane

Databricks operates through two distinct layers.

### Control plane

"Includes the backend services that Databricks manages **in your Databricks account**."

- The **web application** lives here — notebook UI, job scheduler, cluster manager, workspace metadata
- Hosted in **Databricks infrastructure**, not your cloud account
- Your **notebook commands and code** are stored here

### Compute plane

"**Where your data is processed.**" Splits into two variants:

| | **Serverless compute plane** | **Classic compute plane** |
|---|---|---|
| Runs in | **Databricks account** — a compute layer in the same AWS region as your workspace | **Your AWS account**, inside the workspace's virtual network |
| Isolation | "Network boundary for the workspace, with various layers of security" | "Natural isolation because it runs in each customer's own AWS account" |
| You provision infra? | No — Databricks manages it | Yes — you create, configure, manage |

### The mental model

```
┌─────────────────────────────────────┐
│  CONTROL PLANE  (Databricks account)│  ← the brain
│  web app · notebooks UI · scheduler │
│  cluster manager · workspace metadata│
└─────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  COMPUTE PLANE                      │  ← the muscle
│  serverless → Databricks account    │
│  classic    → YOUR AWS account/VPC  │
└─────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  YOUR CLOUD STORAGE (S3)            │  ← the data
└─────────────────────────────────────┘
```

**Remember:** notebook *commands* live in the control plane; *data processing* happens in the compute plane; *your data* stays in your storage.

---

## Workspace storage bucket

**Classic workspaces** require an S3 bucket containing:

- Workspace **system data**
- The Unity Catalog **workspace catalog**
- **Legacy DBFS**

**Serverless workspaces** use Databricks-**managed default storage**, with optional connections to your own cloud storage.

> ⚠️ **Critical (docs verbatim):** *"Do not delete or modify the workspace storage in your cloud account. A Databricks workspace depends on both its control plane databases and its workspace storage for correct operation."*

---

## 🔑 Remember

- **Account** = identity, workspace admin, **metastore governance, billing** — spans regions
- **Workspace** = where users run workloads
- **Control plane** = Databricks-managed backend, in the **Databricks account**
- **Compute plane** = where **data is processed**
- **Serverless compute plane → Databricks account** (same region as workspace)
- **Classic compute plane → your AWS account**, in the workspace VPC
- Classic workspace storage bucket holds: **system data + UC workspace catalog + legacy DBFS**
- **Never delete or modify workspace storage** — the workspace depends on it

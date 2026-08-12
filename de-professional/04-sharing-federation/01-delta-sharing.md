# 4.1 — Delta Sharing / OpenSharing fundamentals

> **Objective:** "Demonstrate delta sharing securely between Databricks deployments…"
>
> Source: [OpenSharing](https://docs.databricks.com/aws/en/delta-sharing/)

⚠️ **Terminology:** the docs now use **OpenSharing** for what was called Delta Sharing. Both names appear; the exam guide says "delta sharing" and "Delta Share". Treat them as the same thing.

---

## What it is

A secure data-sharing platform for exchanging data and AI assets with external users — **regardless of whether the recipient uses Databricks**.

It's also the foundation for two other Databricks features:

- **Databricks Marketplace**
- **Clean Rooms**

⭐ It exists as an **open-source project**, so Delta tables can be shared to non-Databricks platforms. That openness is the whole point — the alternative would be exporting files.

---

## The three objects ⭐

| Object | What it is |
|---|---|
| ⭐ **Provider** | The entity **sharing** data. Requires **at least one Unity Catalog–enabled workspace** to use Databricks' built-in OpenSharing server |
| ⭐ **Recipient** | The entity **receiving** a share |
| ⭐ **Share** | A **read-only collection** of tables, views, volumes, models, and notebooks |

In Unity Catalog, **providers and recipients are registered securable objects** representing organisations and the sharing relationship between them.

```
   PROVIDER                                    RECIPIENT
   (your UC metastore)                         (them)
        │                                          ▲
        │  creates                                 │
        ▼                                          │
     SHARE  ──────── read-only collection ─────────┘
       │
       ├── tables
       ├── views
       ├── volumes      ← D2D only
       ├── models       ← D2D only
       └── notebooks    ← D2D only
```

> ⭐ **Shares are read-only.** A recipient can never write back through a share. If a scenario needs bidirectional flow, that's two shares in opposite directions, or a different mechanism entirely.

---

## Protocol architecture

> "OpenSharing operates as an **open protocol built on Delta Lake**, with Databricks providing a managed server implementation."

Two deployment options:

| | Detail |
|---|---|
| **Databricks-managed server** | The default. Nothing to run |
| **Custom OpenSharing server** | Deploy your own for fully platform-agnostic sharing |

The infrastructure supports:

- ⭐ **Streaming tables**
- ⭐ **Historical queries via Delta time travel**
- **Materialized assets** — availability depends on recipient compute type and the account relationship

---

## Cost model ⭐

Three components:

| Cost | Charged by |
|---|---|
| **Compute** | Databricks |
| **Storage** | Your cloud provider |
| ⭐ **Egress** | Your cloud provider |

⭐ **Sharing within the same region incurs no egress cost.** Cross-cloud or cross-region transfers may trigger cloud vendor charges — unless you use Databricks' **SecureConnect** billing option.

> ⭐ **Exam-relevant framing:** "share data with a partner in another region, minimising cost" → the answer involves **region co-location** or **SecureConnect**, not a different sharing model. The sharing model is chosen by *who the recipient is*, not by cost.

---

## Why share rather than copy

| Copying (ETL export) | Sharing |
|---|---|
| Data duplicated | ⭐ **No duplication** — recipient reads your files |
| Stale the moment it's written | ⭐ **Live** — recipient sees current data |
| You maintain the pipeline | No pipeline |
| Governance ends at export | ⭐ **Governance stays with you** — revoke the share, access stops |
| Egress on every refresh | Egress on read |

⭐ The governance point is the strongest one: with a share, **you retain control**. Revoking a recipient immediately cuts access. An exported CSV is gone forever.

---

## 🔑 Remember

- ⭐ **OpenSharing = Delta Sharing.** Same feature, newer name
- It underpins **Databricks Marketplace** and **Clean Rooms**
- Built on an ⭐ **open protocol**, with an **open-source** implementation — recipients need no Databricks
- Three objects: ⭐ **provider · recipient · share**
- **Providers need at least one UC-enabled workspace**
- ⭐ **Shares are READ-ONLY** collections of tables, views, volumes, models, notebooks
- **Providers and recipients are UC securable objects**
- Supports **streaming tables** and **time travel** historical queries
- Cost = **compute + storage + egress**; ⭐ **no egress within a region**; **SecureConnect** for cross-region
- Sharing beats copying because **governance stays with the provider** — revoke and access ends

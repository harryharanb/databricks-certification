# 1.9 — Cost Model & DBUs

> **Objective:** Understand the platform's compute services, including their characteristics, limitations, and **cost models**, and select the most suitable option for each workload use case.

---

## The DBU

**DBU (Databricks Unit)** = a unit of **processing capability consumed per hour**. It is the metering unit for the Databricks portion of your bill.

```
Classic compute cost  =  (DBUs × $/DBU for that workload tier)  +  cloud infrastructure cost
                          └─ Databricks bill ─┘                    └─ your AWS bill ─┘

Serverless cost       =   DBUs × $/DBU
                          └─ infrastructure is bundled in ─┘
```

> ⭐ The structural difference: with **classic** you pay **two bills** (Databricks + AWS). With **serverless** you pay **one**.

---

## What changes the bill

| Lever | Effect on cost |
|---|---|
| **Workload type** | **Jobs compute has a lower DBU rate than all-purpose** |
| **Photon** | **Different (higher) DBU rate** — pay more per hour, finish sooner |
| **Auto-termination** | Kills idle compute → **the single biggest waste-cutter** |
| **Autoscaling** | Right-sizes worker count to the actual workload |
| **Spot instances** | Cheaper workers — **but the driver is always on-demand** |
| **Instance pools** | **No DBUs while idle** — ⚠️ **but the cloud provider still bills the VMs** |
| **Serverless** | No idle time, fast start — but **you can't tune the infrastructure** |
| **Tags** | ⚠️ Do **not** reduce cost — they **attribute** it per group/project |
| **Single node** | Cheaper for small/non-distributed workloads — no worker fleet |

---

## Cost-optimization reflexes

| Symptom | Fix |
|---|---|
| Clusters left running overnight | **Auto-termination** |
| Production ETL running on all-purpose compute | Move to **jobs compute** |
| Over-provisioned fixed worker count | **Autoscaling** with sensible min/max |
| Fault-tolerant batch, cost-sensitive | **Spot instances** for workers |
| Frequent short clusters, slow starts | **Instance pools** |
| Can't tell which team is spending what | **Tags** |
| Analysts idle between bursts of SQL | **Serverless SQL warehouse** (scales down fast) |

---

## Monitoring usage

Query the **`system.billing.usage`** system table to track usage by workload.

> ⚠️ "There could be up to a **24-hour delay** between when you run a workload and its usage being reflected in the billable usage system table."

---

## 🔑 Remember

- **DBU = processing capability per hour**; the Databricks metering unit
- **Classic = two bills** (DBUs + your cloud infra) · **Serverless = one bill** (infra bundled)
- **Jobs compute DBU rate < all-purpose DBU rate**
- **Photon consumes DBUs at a different rate** — faster, not free
- **Pools: DBU-free while idle, but AWS still charges** ← top distractor
- **Driver is always on-demand** even with spot workers
- **Tags attribute cost; they don't reduce it**
- **`system.billing.usage`**, with **up to 24 hours** of delay

# 1.6 — Access Modes & Lakeguard

> **Objective:** Understand the platform's compute services, including their characteristics and limitations.
>
> Sources: [Standard access mode](https://docs.databricks.com/aws/en/compute/standard-overview) · [Dedicated access mode](https://docs.databricks.com/aws/en/compute/dedicated-overview) · [Lakeguard](https://docs.databricks.com/aws/en/compute/lakeguard) · [Classic compute](https://docs.databricks.com/aws/en/compute/use-compute)

---

## ⚠️ These were renamed — know both names

| Old name | Current name |
|---|---|
| **Shared** access mode | **Standard** |
| **High Concurrency** cluster | **Standard** (this is what it became) |
| **Single user** access mode | **Dedicated** |

Older study material and even some official sample questions still use the old names.

---

## The two access modes

| | **Standard** | **Dedicated** |
|---|---|---|
| **Formerly** | Shared / High Concurrency | Single user |
| **Who can use it** | **Multiple users concurrently**, isolated from each other | **A single user or a single group** (group assignment in Public Preview) |
| **Python** | ✓ all DBR versions | ✓ |
| **SQL** | ✓ all DBR versions | ✓ |
| **Scala** | ✓ **DBR 13.3 LTS+ with Unity Catalog** | ✓ |
| **R** | ❌ **Not supported** | ✓ **Supported** |
| **RDD APIs** | ❌ | ✓ |
| **GPUs** | ❌ | ✓ |
| **Privileged machine access** | ❌ | ✓ |
| **Security** | **Lakeguard** code isolation | Exclusive assignment |

---

## Standard access mode

"Standard compute resources can be used by **any user given permission to do so**." Multiple users share one compute resource concurrently, with **user workload isolation**.

### Recommended for

- **Data engineering and ETL pipelines**
- **Collaborative data science**
- **Interactive data exploration**
- **Cost optimization through resource sharing**

### Language support recap

| Language | Support |
|---|---|
| Python | Full, all DBR versions |
| SQL | Full, all DBR versions |
| Scala | **DBR 13.3 LTS+, requires Unity Catalog** |
| **R** | **Not supported** |

---

## Dedicated access mode

"The compute resource can only be used by the **single user or group assigned to it**."

### Required for workloads needing

- **RDD APIs** — direct access to Spark's Resilient Distributed Dataset functionality
- **GPU resources** — ML and computationally intensive tasks
- **R language support**
- **Privileged system access** — applications needing lower-level machine resources

### Limitations

- **Fine-grained access control requires DBR 15.4 LTS+ and serverless compute enablement**
- **Standard is preferred** for general data engineering, SQL analytics, and collaborative data science — **better cost efficiency**

---

## The "Auto" default in the UI

**Access mode defaults to "Auto"**, which automatically selects **Standard** — *unless* you select:

- an **ML runtime**, or
- a **GPU instance**, or
- a **Databricks Runtime version below 14.3**

…in which case it selects **Dedicated**.

> Memorize the three exceptions: **ML runtime · GPU · DBR < 14.3**

---

## Lakeguard — how Standard mode stays safe

"A set of technologies on Databricks that enforce **code isolation and data filtering**," letting multiple users share compute securely while maintaining **fine-grained access controls**.

### Mechanisms

| Mechanism | How it works |
|---|---|
| **Spark Connect** | "Decouple[s] client applications from the driver" — applications and drivers **no longer share the same JVM or classpath**, preventing unauthorized data access |
| **Container sandboxing** | Each user's application runs in **its own isolated container**, preventing access to other users' data or the underlying machine |
| **UDF isolation** | Sandboxes UDF execution on Spark **executors**, isolates **egress network traffic**, replicates the client environment into the UDF sandbox |

> This is why Standard mode can't do RDDs: Spark Connect decoupling is exactly what removes direct driver/JVM access.

---

## Compute permissions (ordered, cumulative)

```
NO PERMISSIONS  <  CAN ATTACH TO  <  CAN RESTART  <  CAN MANAGE
```

| Permission | Grants |
|---|---|
| **NO PERMISSIONS** | No access |
| **CAN ATTACH TO** | View metrics, attach notebooks |
| **CAN RESTART** | Start, restart, terminate — **includes CAN ATTACH TO** |
| **CAN MANAGE** | Edit configuration and permissions — **includes all prior permissions** |

---

## 🔑 Remember

- **Shared → Standard**, **Single user → Dedicated**, **High Concurrency → Standard**
- **Standard = multi-user, isolated via Lakeguard**; the **default** and the **cost-efficient** choice
- **Dedicated = one user or one group**; required for **RDD, GPU, R, privileged access**
- **R is NOT supported on Standard** — R means **Dedicated**
- **Scala on Standard needs DBR 13.3 LTS+ AND Unity Catalog**
- **"Auto" picks Standard** unless **ML runtime, GPU, or DBR < 14.3** → then Dedicated
- Fine-grained access control on Dedicated: **DBR 15.4 LTS+ + serverless enabled**
- Lakeguard = **Spark Connect decoupling + container sandboxing + UDF sandboxing**
- Permissions ladder: **NO PERMISSIONS < CAN ATTACH TO < CAN RESTART < CAN MANAGE**
- Compute creation: **admins → anything**; **"Unrestricted cluster creation" → all options**; **others → policies only**

# 1.7 — Compute Configuration & Pools

> **Objective:** Understand the platform's compute services, including their characteristics, limitations, and cost models.
>
> Sources: [Configure compute](https://docs.databricks.com/aws/en/compute/configure) · [Pools](https://docs.databricks.com/aws/en/compute/pool-index)

---

## Compute policies

"Policies are a set of rules used to **limit the configuration options available to users** when they create compute resources."

- All users default to the **Personal Compute** policy — a single-machine setup
- Users **without** the "Unrestricted cluster creation" entitlement can create compute **only** via assigned policies
- ⚠️ **Policies are not supported on serverless**

---

## Databricks Runtime version

| Workload | Recommendation |
|---|---|
| **All-purpose compute** | **Current** version |
| **Operational / production jobs** | **LTS (Long Term Support)** version |
| **Data science / ML** | **ML runtime** |

> Exam reflex: "production job, stability matters" → **LTS**.

---

## Photon

**Enabled by default on Databricks Runtime 9.1 LTS and above.** Can be toggled on or off. See `05-compute-types.md` for what it does and doesn't accelerate.

---

## Node types: driver and workers

| Aspect | Detail |
|---|---|
| **Structure** | Compute = **one driver node + worker nodes** |
| **Default sizing** | "The driver node uses the **same instance type as the worker node**" — you can override |
| **Minimum for Spark** | **A single worker is required for Spark jobs** |
| **Zero workers** | **Only non-Spark commands** will run |

### Driver node

- Maintains **notebook state** and the **SparkContext**
- **Select a larger driver type for memory-intensive operations** like `collect()`

> Exam reflex: "driver OOM when collecting results to the driver" → **bigger driver node**, not more workers.

---

## Single-node compute

- Runs **Spark locally** — the **driver acts as both master and worker**
- Suits **small datasets and non-distributed workloads** (e.g. single-machine ML libraries)
- ❌ **Cannot scale to zero workers**
- ❌ **Cannot be converted to a multi-node setup**

---

## Autoscaling

- Databricks "**dynamically reallocates workers** to account for the characteristics of your job"
- You specify **minimum and maximum worker counts**

| Workspace plan | Autoscaling type |
|---|---|
| **Premium** | **Optimized autoscaling** |
| **Standard plan** | **Standard autoscaling** (different scaling behavior) |

---

## Spot instances

> "The first instance will always be on-demand (**the driver node is always on-demand**) and subsequent instances will be spot instances."

- Cheaper workers, at the risk of reclamation
- ⭐ **The driver is never a spot instance** — memorize this

---

## Automatic termination

Specify an **inactivity period**; Databricks terminates idle compute after it expires.

> This is the **primary idle-cost control** for classic compute.

---

## Tags

"Tags allow you to easily **monitor the cost** of compute resources used by various groups in your organization."

- Applied as **key-value pairs**
- Propagate to **cloud resources and usage logs**
- ⚠️ Tags **don't reduce** cost — they **attribute** it

---

## Other configuration options

| Option | Purpose |
|---|---|
| **Instance profiles** | S3 access from classic compute |
| **Availability zone** | AZ selection |
| **AWS Capacity Blocks** | Reserved capacity support |
| **EBS volumes** | Local storage configuration |
| **Local disk encryption** | Encrypt data on local disks |
| **Spark configurations** | Custom Spark configs (⚠️ mostly unsupported on serverless) |
| **Compute log delivery** | To **volumes, S3, or DBFS** |
| **Environment variables** | Custom env vars (⚠️ unsupported on serverless) |

---

## Instance pools

"Databricks pools are a set of **idle, ready-to-use instances**."

### How they work

- Pre-provisioned instances wait in the pool
- Clusters draw nodes from the pool instead of provisioning fresh
- When a cluster releases an instance, "it **returns to the pool** and is free for another cluster to use"

### Benefit

> "When cluster nodes are created using the idle instances, **cluster start and auto-scaling times are reduced**."

### 💰 Billing — know both halves

| | Charged? |
|---|---|
| **DBUs while idle in the pool** | ❌ **No** — "Databricks does not charge DBUs while instances are idle in the pool" |
| **Cloud provider (AWS) instance cost** | ✅ **Yes** — "Instance provider billing does apply" |

> ⭐ Classic exam distractor: an answer claiming pools are "free while idle." They're **DBU-free**, not **cost-free**.

### Limitation

**Pools are not supported on serverless compute.**

---

## 🔑 Remember

- **Policies limit config options**; default is **Personal Compute**; **not available on serverless**
- Runtime choice: **current** for all-purpose, **LTS for production jobs**, **ML runtime** for DS
- **Photon default on DBR 9.1 LTS+**
- **Driver defaults to the same instance type as workers**
- Driver holds **notebook state + SparkContext** → size up for **`collect()`**
- **Spark needs ≥1 worker**; **0 workers = non-Spark commands only**
- **Single node**: driver is master **and** worker; **can't scale to 0**, **can't convert to multi-node**
- Autoscaling: **min/max workers**; **Premium = optimized**, **Standard plan = standard**
- ⭐ **The driver node is always on-demand**, even when workers are spot
- **Auto-termination** is the main idle-cost lever
- **Tags attribute cost**, they don't reduce it
- ⭐ **Pools: no DBUs while idle, but AWS still bills the instances**
- Pools **reduce cluster start and autoscaling time** — and **don't work with serverless**

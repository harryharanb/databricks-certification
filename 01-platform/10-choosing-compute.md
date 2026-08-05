# 1.10 — Choosing the Right Compute ⭐⭐

> **Objective:** …and **select the most suitable option for each workload use case**.

**This is the file to reread.** Most Domain 1 questions are scenario-based: a paragraph of requirements, then "which compute meets these requirements?"

---

## How to read these questions

1. **Find the binding constraint.** Every scenario buries one requirement that eliminates three answers. Look for:
   - a **language** (R, Scala) → access mode
   - a **startup-time** requirement → serverless vs. classic
   - **concurrency** ("multiple analysts", "simultaneous users") → Standard / serverless SQL
   - a **cost** phrase ("avoid unnecessary scaling", "manage cost") → autoscaling, jobs compute, auto-termination
   - a **capability** (init script, RDD, GPU, Spark UI, pool) → **rules out serverless**
   - **scheduled vs. interactive** → jobs vs. all-purpose
2. **Eliminate on limitations first** — it's faster than reasoning about which is "best."
3. Prefer the **managed / cheaper** option when nothing rules it out (serverless SQL warehouse, jobs compute, Standard access mode).

---

## The decision table

| Scenario / constraint | Answer |
|---|---|
| Many analysts running **ad hoc SQL** all day; need **fast startup, high concurrency, cost control** | **Serverless SQL warehouse** (2–6 s start, autoscales) |
| **Scheduled / automated ETL job** | **Jobs compute** — ephemeral, cheaper DBU rate |
| **Interactive development**, notebooks, team collaboration | **All-purpose compute, Standard access mode**, with auto-termination |
| Workload needs **R** | **Dedicated access mode** (R is unsupported on Standard *and* serverless) |
| Workload needs **RDD APIs, GPUs, or privileged machine access** | **Dedicated access mode**, classic compute |
| Needs **init scripts, instance pools, custom Spark configs, or the Spark UI** | **Classic compute** — serverless supports none of these |
| **Frequent short-lived clusters**; startup latency hurts | **Instance pools** |
| **Small dataset / single-machine ML library**, non-distributed | **Single-node compute** |
| **Cost-sensitive, fault-tolerant** batch | **Spot instances** for workers (driver stays on-demand) |
| Serverless **not available in region**, or **custom networking / database federation** | **Pro SQL warehouse** |
| **Sub-second reads**, high concurrency, SELECT-only | **Lakehouse Real-Time (Beta)** |
| **Production job**, stability matters | Classic **jobs compute** on an **LTS runtime** |
| Driver **OOM** during `collect()` | **Larger driver node type** (not more workers) |
| Rapid iteration + **reliable rollbacks + audit trail + single source of truth for BI and AI** | **Delta Lake ACID + time travel, governed by Unity Catalog** |
| Team needs to know **which group is spending what** | **Tags** |

---

## Quick eliminations by keyword

| If the scenario says… | Then… |
|---|---|
| "R" | **Dedicated** — never Standard, never serverless |
| "RDD" | **Dedicated** — never Standard, never serverless, and **Photon won't help** |
| "GPU" | **Dedicated** |
| "init script" / "instance pool" / "environment variable" | **Not serverless** |
| "Spark UI" / "Spark logs" | **Not serverless** |
| "cache the DataFrame" | **Not serverless** |
| "scheduled" / "automated" / "nightly" | **Jobs compute**, not all-purpose |
| "multiple users" / "simultaneous" / "concurrent" | **Standard** access mode or **serverless SQL warehouse** |
| "fast startup" / "seconds" | **Serverless** |
| "production" / "stability" | **LTS** runtime |
| "sub-second" + "SELECT only" | **Lakehouse Real-Time** |
| "reduce startup time for frequent clusters" | **Pools** |

---

## ⚠️ Legacy terminology trap

The official sample-question set still contains an item whose keyed answer is:

> *"A high-concurrency cluster with autoscaling enabled"* — for the scenario: multiple analysts running ad hoc SQL, needing efficient query performance, fast startup, multiple simultaneous users, and cost control.

**"High Concurrency" is the old name for what is now Standard access mode.** If both modern and legacy phrasing appear as options, choose the one whose **described characteristics** match (multi-user isolation + autoscaling), not the one whose label looks newer.

Other renames that may show up in answer choices:

| Old | New |
|---|---|
| Shared access mode / High Concurrency | **Standard** |
| Single user access mode | **Dedicated** |
| Databricks Repos | **Git Folders** |
| Databricks Asset Bundles | **Declarative Automation Bundles** |
| Delta Live Tables (DLT) | **Lakeflow Spark Declarative Pipelines** |
| Workflows | **Lakeflow Jobs** |

---

## Worked examples from the official sample questions

**Q:** A data engineer requires rapid iteration on pipelines while maintaining reliable rollbacks after bad ingests, ensuring audit trails for regulatory compliance, and providing consistent access to a single source of truth for both AI and BI workloads.
**A:** **Delta Lake ACID transactions and time travel, governed by Unity Catalog for consistent access and lineage.**
*Why:* "rollbacks" → time travel; "audit trails" → transaction log + UC auditing; "single source of truth for AI and BI" → the lakehouse premise.

**Q:** A team supports multiple business analysts running ad hoc SQL throughout the day on curated Delta tables. Needs efficient query performance, fast cluster startup, support for multiple simultaneous users, while managing cost by avoiding unnecessary scaling to very large clusters.
**A:** **A high-concurrency cluster with autoscaling enabled** *(legacy phrasing for Standard access mode; the modern equivalent is a serverless SQL warehouse).*
*Why:* "multiple simultaneous users" rules out single-user/dedicated; "avoiding unnecessary scaling" rules out a fixed large cluster; "fast startup" rules out a plain job cluster.

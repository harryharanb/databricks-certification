# Domain 1 — Databricks Data Intelligence Platform

**Weight: 6% · ~3 of 45 questions**

## Official objectives

1. Understand the **core components** of the Databricks Data Intelligence Platform, such as its architecture, Delta Lake, and Unity Catalog.
2. Understand the platform's **compute services**, including their **characteristics, limitations, and cost models**, and **select the most suitable option for each workload use case**.

> Objective 2 is where the questions actually land. Only ~3 questions come from this domain, and they're almost always: *"here are the constraints (cost / startup time / concurrency / language) — pick the compute."* Prioritize `09-choosing-compute.md` over everything else.

## Topics in this domain

| # | Topic | File | Covers objective |
|---|---|---|---|
| 1 | Platform architecture | [`01-architecture.md`](01-architecture.md) | 1 |
| 2 | Lakehouse & medallion | [`02-lakehouse.md`](02-lakehouse.md) | 1 |
| 3 | Delta Lake & ACID | [`03-delta-lake.md`](03-delta-lake.md) | 1 |
| 4 | Unity Catalog | [`04-unity-catalog.md`](04-unity-catalog.md) | 1 |
| 5 | Compute types | [`05-compute-types.md`](05-compute-types.md) | 2 |
| 6 | Access modes & Lakeguard | [`06-access-modes.md`](06-access-modes.md) | 2 |
| 7 | Compute configuration | [`07-compute-config.md`](07-compute-config.md) | 2 |
| 8 | Serverless limitations | [`08-serverless-limitations.md`](08-serverless-limitations.md) | 2 |
| 9 | Cost model & DBUs | [`09-cost-model.md`](09-cost-model.md) | 2 |
| 10 | **Choosing compute** ⭐ | [`10-choosing-compute.md`](10-choosing-compute.md) | 2 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | both |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | both |

## Suggested study order

1. **First pass (understand):** 01 → 02 → 03 → 04 (concepts) then 05 → 06 → 07 (compute mechanics)
2. **Second pass (exam-focused):** 08 → 09 → 10 — limitations, cost, and the decision table are what get tested
3. **Before the exam:** `CHEATSHEET.md` only (~5 min glance), then `SELF-CHECK.md`

## Sources

All notes compiled from the official Databricks AWS docs (crawled August 2026):

- [Architecture](https://docs.databricks.com/aws/en/getting-started/architecture) · [High-level architecture](https://docs.databricks.com/aws/en/getting-started/high-level-architecture)
- [Compute](https://docs.databricks.com/aws/en/compute/) · [Classic compute](https://docs.databricks.com/aws/en/compute/use-compute) · [Configure compute](https://docs.databricks.com/aws/en/compute/configure)
- [Standard access mode](https://docs.databricks.com/aws/en/compute/standard-overview) · [Dedicated access mode](https://docs.databricks.com/aws/en/compute/dedicated-overview) · [Lakeguard](https://docs.databricks.com/aws/en/compute/lakeguard)
- [SQL warehouse types](https://docs.databricks.com/aws/en/compute/sql-warehouse/warehouse-types) · [Photon](https://docs.databricks.com/aws/en/compute/photon) · [Pools](https://docs.databricks.com/aws/en/compute/pool-index)
- [Serverless compute](https://docs.databricks.com/aws/en/compute/serverless/) · [Serverless limitations](https://docs.databricks.com/aws/en/compute/serverless/limitations)
- [Lakehouse](https://docs.databricks.com/aws/en/lakehouse/) · [Medallion](https://docs.databricks.com/aws/en/lakehouse/medallion) · [ACID](https://docs.databricks.com/aws/en/lakehouse/acid) · [Delta Lake](https://docs.databricks.com/aws/en/delta/) · [Unity Catalog](https://docs.databricks.com/aws/en/data-governance/unity-catalog/)

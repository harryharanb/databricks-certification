# §10 — Data Modeling

> ⭐⭐ **Almost entirely new versus the Associate.** Only the liquid clustering objective links back.

## Official objectives

1. "Design and implement **scalable data models using Delta Lake** to manage large datasets."
2. "Simplify data layout decisions and optimize query performance using **Liquid Clustering**." 🔗
3. "Identify the **benefits of using liquid Clustering over Partitioning and ZOrder**."
4. "Design **Dimensional Models** for analytical workloads, ensuring efficient querying and aggregation."

Plus two objectives that appear **only in the sample questions**:

5. "Understand **Delta Lake's catalog-metastore operations** and ACID compliance behavior" *(Q1)*
6. "Apply **Delta Lake clone** to learn how **shallow and deep clones** interact with source/target tables" *(Q8)*

## Topics

| # | Topic | File | State |
|---|---|---|---|
| 1 | Scalable Delta models | [`01-scalable-delta-models.md`](01-scalable-delta-models.md) | ⭐ New |
| 2 | Clustering vs. partitioning vs. Z-ORDER | [`02-clustering-vs-partitioning.md`](02-clustering-vs-partitioning.md) | ⭐ Extends Associate |
| 3 | Dimensional modeling ⭐⭐ | [`03-dimensional-modeling.md`](03-dimensional-modeling.md) | ⭐⭐ All new |
| 4 | Catalog & metastore operations | [`04-catalog-metastore-ops.md`](04-catalog-metastore-ops.md) | ⭐ New |
| 5 | Delta `CLONE` — shallow vs. deep ⭐⭐ | [`05-clone.md`](05-clone.md) | ⭐⭐ All new |

🔗 Liquid clustering mechanics are unchanged from the Associate → [`../../de-associate/06-troubleshooting/04-liquid-clustering.md`](../../de-associate/06-troubleshooting/04-liquid-clustering.md). File 2 here covers only the *comparison* the Professional objective asks for.

## Why this section is a step up

The Associate treats table layout as a **troubleshooting** topic — you reach for liquid clustering when queries are slow. The Professional treats it as a **design** topic: you decide the model up front, for datasets large enough that getting it wrong is expensive to correct.

Two of the sample questions land here, and both reward precision over intuition:

- **Q3** — which column to partition on, given a schema (answer: the **low-cardinality** one)
- **Q8** — sharing a subset of columns under different names (answer: a **view**, not a `DEEP CLONE`)

⭐ Both have a tempting heavier answer and a correct simpler one. That's the flavour of this section.

## Sources

[Delta CLONE](https://docs.databricks.com/aws/en/delta/clone) · [Data skipping](https://docs.databricks.com/aws/en/delta/data-skipping) · [Liquid clustering](https://docs.databricks.com/aws/en/delta/clustering) · [Best practices](https://docs.databricks.com/aws/en/delta/best-practices)

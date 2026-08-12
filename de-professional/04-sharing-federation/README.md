# §4 — Data Sharing and Federation

> ⭐⭐ **Entirely new versus the Associate.** Nothing here links back.

## Official objectives

1. "Demonstrate delta sharing securely between Databricks deployments using **Databricks to Databricks Sharing (D2D)** or to external platforms using the **open sharing protocol (D2O)**."
2. "Configure **Lakehouse Federation** with proper governance across the supported source Systems."
3. "Use **Delta Share** to share live data from Lakehouse to any computing platform."

## ⚠️ Read this first

**Delta Sharing and Lakehouse Federation were REMOVED from the Associate exam in the May 2026 revision.** Your Associate notes tell you — correctly, for that exam — to skip them.

That guidance does not apply here. These topics didn't leave the certification path; they **moved up a level**. If you studied the Associate after May 2026, this section is 100% unfamiliar ground.

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Delta Sharing / OpenSharing fundamentals | [`01-delta-sharing.md`](01-delta-sharing.md) |
| 2 | D2D vs. D2O ⭐ | [`02-d2d-vs-d2o.md`](02-d2d-vs-d2o.md) |
| 3 | Lakehouse Federation ⭐ | [`03-lakehouse-federation.md`](03-lakehouse-federation.md) |

## The distinction that matters most

These two features sound similar and do opposite things:

```
   DELTA SHARING              LAKEHOUSE FEDERATION
   ─────────────              ────────────────────
   YOUR data                  SOMEONE ELSE'S data
        │                            │
        ▼                            ▼
   pushed OUT to                queried IN PLACE
   a recipient                  from Databricks

   "let them read              "let me read their
    my tables"                  tables without
                                copying them"
```

⭐ **Delta Sharing = outbound. Lakehouse Federation = inbound.** Both are governed by Unity Catalog; both avoid copying data. If an exam scenario is about *giving* data to someone, it's sharing. If it's about *reading* an external system, it's federation.

## Sources

[OpenSharing / Delta Sharing](https://docs.databricks.com/aws/en/delta-sharing/) · [Lakehouse Federation](https://docs.databricks.com/aws/en/query-federation/)

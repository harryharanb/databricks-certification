# Performance tuning — salting, skew, and shuffle mechanics

> ### 📎 Not required for the exam
>
> **Skew, shuffle, and spill are Associate Domain 6 material** — the highest-value file
> in that domain, and the official sample question set opens with a skew question.
> [`../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../de-associate/06-troubleshooting/03-skew-shuffle-spill.md)
> is **complete for the exam**: how to spot skew in the Spark UI, why **AQE skew join
> handling is the first fix**, and salting named as the manual fallback.
>
> This page goes one level deeper: **how salting is actually implemented**, and why
> something that looks equivalent — a plain `repartition` on the key plus a random
> column — doesn't behave the way it looks like it should.

**Extends:** [`../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../de-associate/06-troubleshooting/03-skew-shuffle-spill.md) · related: [`../de-professional/06-cost-performance/04-query-profile.md`](../de-professional/06-cost-performance/04-query-profile.md)

> **A note on sourcing:** salting is a general Spark technique, not a Databricks
> feature — there's no official Databricks doc page to quote for the implementation
> itself. What *is* Databricks-specific and doc-sourced (AQE property names and
> defaults, the 256 MB / 5× skew thresholds) already lives in the domain file this
> page extends. This page is community/engineering-practice knowledge, not a
> documented Databricks guarantee — treat the code patterns below as a starting
> point to adapt and test, not a copy-pasted official recipe.

---

**This is meant to grow into a general performance-tuning deep dive** — salting is the first topic; more will land here as it comes up (join strategies, spill remedies in more depth, AQE internals, etc.).

---

## 1. Salting a skewed join ⭐

The idea: append a random `salt` column to the skewed side, then **replicate** the other side once per salt bucket so both sides can still match on `(key, salt)` instead of `key` alone.

```python
from pyspark.sql import functions as F

N = 20  # salt buckets — tune to spread the hot key across enough partitions

# 1. Salt the skewed side
skewed_df = skewed_df.withColumn("salt", (F.rand() * N).cast("int"))

# 2. Replicate the other side across every salt bucket
salt_range = spark.range(0, N).withColumnRenamed("id", "salt")
other_df_salted = other_df.crossJoin(salt_range)

# 3. Join on (key, salt) instead of just key
result = (
    skewed_df.join(
        other_df_salted,
        on=(skewed_df.key == other_df_salted.key) & (skewed_df.salt == other_df_salted.salt),
        how="inner",
    )
    .drop("salt")
)
```

A hot key that used to land on one task now lands on `N` tasks — one per salt value — because the effective join key is now `(key, salt)`, not `key` alone.

⚠️ **Cost trade-off:** the replication in step 2 multiplies the other side's row count by `N`. This only pays off when the *non-skewed* side is small-to-moderate, or when you isolate just the known hot keys and only replicate those (skip salting the rest of the table, union the results back together). If the other side is also large, salting can cost more than it saves — that's usually a sign to broadcast instead, if it fits under `spark.sql.autoBroadcastJoinThreshold`.

---

## 2. Salting a skewed aggregation (`groupBy`) ⭐

⭐ **AQE's skew handling is join-specific — `spark.sql.adaptive.skewJoin.enabled` rewrites skewed sort-merge joins, but does nothing for a plain `groupBy` shuffle.** For aggregation skew, salting is the primary tool, not a fallback behind an automatic feature. A two-stage aggregation is the standard shape:

```python
N = 20

# Stage 1: salt the key, aggregate within each (key, salt) sub-group —
# spreads the hot key's rows across N partial aggregates instead of one
partial = (
    df.withColumn("salt", (F.rand() * N).cast("int"))
      .groupBy("key", "salt")
      .agg(F.sum("amount").alias("partial_sum"))
)

# Stage 2: drop the salt, combine the partials back into the real per-key result
final = partial.groupBy("key").agg(F.sum("partial_sum").alias("total_sum"))
```

This works cleanly for **algebraic/associative aggregates** — `sum`, `count`, `min`, `max` — because a partial-sum-of-partial-sums equals the full sum. It needs more care for exact `count(distinct ...)` (partial dedup across salt buckets isn't automatically correct); `approx_count_distinct` sidesteps that.

---

## 3. Why `repartition(key, rand())` doesn't fix join/groupBy skew ⚠️

The natural-looking shortcut — skip the join-key/replication dance, just `repartition` on the key plus a random column:

```python
df.repartition(N, "key", F.rand())
```

**Three variants, three different outcomes:**

| Call | What happens | Fixes join/groupBy skew? |
|---|---|---|
| `coalesce(n)` | Merges existing partitions **without a shuffle** — can only combine, never split | ❌ **Can make it worse** — piles more onto an already-oversized partition. The exam's documented "backwards" distractor |
| `repartition(n, "key")` | Hash-partitions by `key` alone — **exactly what the join/groupBy's own shuffle already does** | ❌ **No-op** — same distribution recreated, possibly an extra wasted shuffle |
| `repartition(n, "key", F.rand())` | Hashes on `(key, rand())` — random value dominates, rows scatter quasi-randomly, *this* DataFrame looks balanced | ❌ **Doesn't survive a downstream `join`/`groupBy` on `key`** — see below |

The third one is the trap. A `groupBy("key")` or `join(other, "key")` that follows has a `requiredChildDistribution` of `HashPartitioning(key)` — not `(key, rand)`. Since your repartition produced `(key, rand)` partitioning, it doesn't satisfy that requirement, so Catalyst inserts **another** Exchange that reshuffles purely by `key` — throwing away the random spread and reproducing the exact same skew at that second shuffle. The random column was never part of the join/group predicate, so it can't influence how that operator itself partitions the data.

This is the real difference from actual salting (§1–2): salting makes the salt part of the **operation's own key** (the join condition, the `groupBy` columns), so the shuffle Spark performs *for that operation* is what spreads the hot key. `repartition(key, rand())` changes physical layout upstream of an operator that's going to re-derive its own layout anyway.

### Where it *is* the right, simpler fix ⭐

When there's **no downstream shuffle on that key** — i.e. you're balancing a **write**, not a join or aggregation. Classic case: writing a Delta table `PARTITIONED BY (date)` where one date has far more rows, producing one huge output file (or one slow write task) for that partition value:

```python
df.repartition(N, "date", F.rand()).write.partitionBy("date").saveAsTable(...)
```

There's no subsequent operator demanding `HashPartitioning(date)` here — the write just consumes whatever physical partitioning exists — so spreading each date's rows across `N` tasks genuinely fixes the imbalance. It's simpler than full salting because there's no "other side" to replicate or match against. This case only.

---

## 4. Choosing the salt bucket count, and when to bother ⭐

- Pick `N` as a small multiple of the cluster's core count — enough to actually spread the hot key across parallel tasks, not so large that per-partition/per-task overhead (scheduling, small output files) dominates. 10–50 is a typical starting range; tune from the Spark UI's post-fix task-duration spread rather than guessing once.
- For a **join**: confirm `spark.sql.adaptive.skewJoin.enabled` is actually active and check whether AQE's thresholds (256 MB **and** 5× median, per the domain file) are catching the skew before reaching for manual salting. Salting a join is for skew AQE's thresholds don't catch, or extreme skew where AQE's own split sub-partitions are still large.
- For an **aggregation**: there's no AQE equivalent, so salting is the default tool once skew shows up in a `groupBy`, not a fallback.

---

## 🔑 Takeaways

- ⭐ **Salting works by making the salt part of the operation's actual key** (join condition or `groupBy` columns) — not by pre-shuffling the data some other way beforehand
- ⭐ **Join salting**: salt the skewed side, replicate the other side across every salt bucket, join on `(key, salt)`. Cost scales with the replicated side's size — isolate hot keys if the other side is large
- ⭐ **Aggregation salting**: two-stage `groupBy(key, salt)` → `groupBy(key)` — works for algebraic aggregates (`sum`/`count`/`min`/`max`); `count(distinct ...)` needs `approx_count_distinct` or extra care
- ⚠️⭐ **AQE skew handling is join-only** — it does not help a skewed `groupBy`, which is why salting is the *primary* aggregation-skew tool, not a fallback
- ⚠️ **`coalesce` cannot fix skew** — merge-only, no shuffle, can only make an oversized partition bigger
- ⚠️ **`repartition(key)` alone is a no-op** — reproduces the same hash partitioning the join/groupBy shuffle already uses
- ⚠️⭐ **`repartition(key, rand())` does not survive a downstream join/groupBy on that key** — the operator's own required distribution forces a second shuffle keyed purely on `key`, recreating the skew. It only works when nothing downstream re-shuffles on the key — i.e. balancing a **write**, not a join/aggregation

---

## What could not be verified

- ⚠️ **No official Databricks documentation covers the salting implementation itself** — this page is general Spark/engineering practice, unlike the AQE property names and skew thresholds in the domain file, which are doc-sourced. Test the patterns above against your own skew profile before relying on them.
- ⚠️ **The exact overhead of the extra Exchange from a "wasted" `repartition(n, "key")` before a join/groupBy** wasn't measured here — Catalyst may or may not elide it depending on plan specifics; treated as a correctness argument (it doesn't fix skew), not a measured performance claim.

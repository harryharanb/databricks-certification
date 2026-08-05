# 3.5 — Deduplication & Aggregation

> **Objective:** Perform **data deduplication** operations and **aggregate** operations on DataFrames, such as **count, approximate count distinct, and mean, summary**.

The objective names four aggregate operations explicitly. Know each by name.

---

## Deduplication ⭐

### `distinct()` vs. `dropDuplicates()`

```python
df_unique = df_customer.distinct()                    # ALL columns must match
df_unique = df_customer.dropDuplicates()              # identical to distinct()
df_unique = df_customer.dropDuplicates(["order_id"])  # ⭐ subset of columns
```

| Method | Compares |
|---|---|
| **`distinct()`** | **All columns** — a row is a duplicate only if every value matches |
| **`dropDuplicates()`** | All columns (same as `distinct()`) when called with no arguments |
| ⭐ **`dropDuplicates(["col", ...])`** | **Only the listed columns** — this is the real difference |

> ⭐⭐ **The distinction that gets tested:** `distinct()` **cannot** take a subset of columns. `dropDuplicates(subset)` **can**. For "keep one row per `order_id`," you need **`dropDuplicates(["order_id"])`**.
>
> ⚠️ Which row survives is **not deterministic**. To control it, use a window function (below).

### Deterministic dedup — keep the latest record

```python
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, col

w = Window.partitionBy("order_id").orderBy(col("updated_at").desc())

df_latest = (df
    .withColumn("rn", row_number().over(w))
    .filter(col("rn") == 1)
    .drop("rn"))
```

> ⭐ This is the standard **silver-layer dedup pattern** — "keep the most recent version of each record."

### SQL

```sql
SELECT DISTINCT * FROM t;

-- keep the latest per key
SELECT * EXCEPT (rn) FROM (
  SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn
  FROM t
) WHERE rn = 1;
```

### Streaming dedup

```python
df.dropDuplicatesWithinWatermark(["order_id"])
```
Deduplicates within a watermark window so state doesn't grow unbounded.

---

## Aggregations

### `groupBy().agg()`

```python
from pyspark.sql.functions import avg, count, col

df_customer.groupBy("c_mktsegment").agg(avg(df_customer["c_acctbal"]))

df_customer.groupBy("c_mktsegment", "c_nationkey").agg(     # multiple keys
    avg(df_customer["c_acctbal"]))
```

**Multiple aggregates with aliases:**

```python
from pyspark.sql.functions import count, avg, sum, max, approx_count_distinct

df.groupBy("region").agg(
    count("*").alias("n_orders"),
    avg("amount").alias("avg_amount"),
    sum("amount").alias("total"),
    max("order_date").alias("latest"),
    approx_count_distinct("customer_id").alias("approx_customers"),
)
```

**Chained example:**

```python
df_chained = (
    df_order.filter(col("o_orderstatus") == "F")
      .groupBy(col("o_orderpriority"))
      .agg(count(col("o_orderkey")).alias("n_orders"))
      .sort(col("n_orders").desc()))
```

---

## The four named operations ⭐

### 1. `count`

| Form | Meaning |
|---|---|
| **`df.count()`** | ⭐ An **action** — returns a Python int, the row count |
| **`count("*")`** | Aggregate — counts **all rows including nulls** |
| **`count("col")`** | Aggregate — counts **non-null values** in that column |
| **`countDistinct("col")`** | **Exact** distinct count — requires a **shuffle**, expensive |

> ⭐ **`count("*")` counts nulls; `count("col")` does not.** A frequently tested distinction.

### 2. `approx_count_distinct` ⭐

```python
from pyspark.sql.functions import approx_count_distinct

df.agg(approx_count_distinct("customer_id").alias("approx_customers"))
df.agg(approx_count_distinct("customer_id", rsd=0.05))   # 5% relative error
```

```sql
SELECT approx_count_distinct(customer_id) FROM t;
```

- Uses the **HyperLogLog** algorithm
- ⭐ **Much faster and far less memory** than exact `countDistinct` on high-cardinality columns
- Trades **exactness for speed**; `rsd` sets the maximum relative standard deviation (**default ~5%**)

> ⭐ **Exam framing:** "count distinct users over a huge dataset, exact precision not required" → **`approx_count_distinct`**. That's precisely why the objective names it.

### 3. `mean` / `avg`

```python
from pyspark.sql.functions import mean, avg

df.agg(mean("amount"))    # mean() and avg() are ALIASES — identical
df.agg(avg("amount"))
```

⚠️ Ignores nulls: the average is over **non-null** values only.

### 4. `summary()` ⭐

```python
df.summary().show()
df.summary("count", "mean", "stddev", "min", "max").show()
df.select("amount", "quantity").summary().show()
```

**Default statistics:** `count` · `mean` · `stddev` · `min` · **`25%` · `50%` · `75%`** · `max`

| Method | Statistics |
|---|---|
| **`summary()`** | count, mean, stddev, min, **25%, 50%, 75%**, max — ⭐ **includes percentiles**, and accepts custom stats |
| **`describe()`** | count, mean, stddev, min, max — ⭐ **no percentiles** |

> ⭐ **`summary()` vs. `describe()`: percentiles.** `summary()` has them (and is configurable); `describe()` doesn't. That's the whole distinction, and it's exactly the kind of detail this objective invites.

---

## Other common aggregates

| Function | Purpose |
|---|---|
| `sum` / `min` / `max` | Standard |
| `stddev`, `variance` | Dispersion |
| `first`, `last` | First/last value in the group |
| `collect_list` | All values → array (**keeps duplicates**) |
| `collect_set` | Distinct values → array |
| `percentile_approx` | Approximate percentile |

---

## Window functions

```python
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, rank, dense_rank, lag, lead, sum

w = Window.partitionBy("region").orderBy(col("order_date"))

df.withColumn("rn",          row_number().over(w))
df.withColumn("running_tot", sum("amount").over(w))
df.withColumn("prev_amount", lag("amount", 1).over(w))
```

| Function | Behavior on ties |
|---|---|
| **`row_number()`** | Always unique: 1, 2, 3, 4 |
| **`rank()`** | Ties share a rank, then **skips**: 1, 2, 2, 4 |
| **`dense_rank()`** | Ties share a rank, **no skip**: 1, 2, 2, 3 |

> ⭐ **`row_number()` for dedup** (guaranteed one row per key); `rank`/`dense_rank` for genuine ranking.

---

## 🔑 Remember

- ⭐⭐ **`distinct()` = all columns only.** **`dropDuplicates(["col"])` = subset** — that's the difference
- Which duplicate survives is **not deterministic** → use **`row_number()` over a window** to control it
- ⭐ **`count("*")` counts nulls; `count("col")` counts only non-nulls**
- **`df.count()`** is an **action** returning an int
- ⭐ **`approx_count_distinct`** = **HyperLogLog**, far faster/cheaper than exact `countDistinct`; **`rsd` default ~5%**
- ⭐ **`mean()` and `avg()` are aliases**; both **ignore nulls**
- ⭐ **`summary()` includes 25%/50%/75% percentiles and takes custom stats; `describe()` does not**
- `summary()` defaults: **count, mean, stddev, min, 25%, 50%, 75%, max**
- **`collect_list` keeps duplicates; `collect_set` doesn't**
- ⭐ **`row_number` (unique) vs `rank` (skips) vs `dense_rank` (no skip)**
- Aggregate with **`.groupBy(...).agg(...)`**, alias with **`.alias()`**

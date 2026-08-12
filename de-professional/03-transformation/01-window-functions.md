# 3.1 — Advanced window functions

> **Objective:** "Write efficient Spark SQL and PySpark code to apply advanced data transformations, including **window functions**, joins, and aggregations…"

🔗 Joins, unions and aggregations are unchanged → [`../../de-associate/03-transformation/03-joins-unions.md`](../../de-associate/03-transformation/03-joins-unions.md) and [`05-dedup-aggregation.md`](../../de-associate/03-transformation/05-dedup-aggregation.md).

⭐ **Window functions are named as an objective here but not in the Associate**, where they appear only as a deduplication technique.

---

## Anatomy

```python
from pyspark.sql.window import Window
from pyspark.sql.functions import row_number, lag, sum as _sum

w = Window.partitionBy("region").orderBy(col("order_date"))
```

| Clause | Purpose |
|---|---|
| **`partitionBy`** | Reset the calculation per group |
| **`orderBy`** | Ordering within the partition |
| ⭐ **frame** (`rowsBetween` / `rangeBetween`) | Which rows the function sees |

⭐⭐ **The frame is what "advanced" means here.** Ranking functions ignore it; aggregate functions over a window depend on it entirely, and the default is easy to get wrong.

---

## Ranking

| Function | Ties |
|---|---|
| ⭐ **`row_number()`** | Always unique: 1, 2, 3, 4 |
| **`rank()`** | Share, then **skip**: 1, 2, 2, 4 |
| **`dense_rank()`** | Share, **no skip**: 1, 2, 2, 3 |
| **`ntile(n)`** | Buckets into `n` groups |

⭐ **`row_number()` for deduplication** — it guarantees exactly one row per key. `rank()` returns two rows on a tie, which silently breaks a "latest per key" query.

```sql
SELECT * EXCEPT (rn) FROM (
  SELECT *, row_number() OVER (PARTITION BY order_id ORDER BY updated_at DESC) AS rn
  FROM orders
) WHERE rn = 1;
```

---

## Frames ⭐⭐

```python
Window.partitionBy("region").orderBy("order_date") \
      .rowsBetween(Window.unboundedPreceding, Window.currentRow)   # running total
```

| Frame | Meaning |
|---|---|
| `unboundedPreceding` → `currentRow` | ⭐ **Running total** |
| `unboundedPreceding` → `unboundedFollowing` | Whole partition |
| `-2` → `currentRow` | Trailing 3-row window |
| `-1` → `1` | Centred 3-row window |

### ⚠️ The default frame trap

**With an `orderBy`, an aggregate window defaults to `RANGE BETWEEN unboundedPreceding AND currentRow`** — a running total. **Without an `orderBy`, it defaults to the whole partition.**

```python
# running total — orderBy present
Window.partitionBy("region").orderBy("order_date")

# partition total — no orderBy
Window.partitionBy("region")
```

⭐⭐ **Adding an `orderBy` to a `sum()` window silently changes it from a partition total to a running total.** No error, different numbers.

### `ROWS` vs. `RANGE`

| | Counts |
|---|---|
| **`rowsBetween`** | ⭐ **Physical rows** |
| **`rangeBetween`** | ⭐ **Values of the ordering column** — ties are one unit |

⚠️ With duplicate `orderBy` values, `RANGE` includes **all** tied rows while `ROWS` takes them positionally. `RANGE` is the default — another quiet difference.

---

## Offset and analytic functions

| Function | Purpose |
|---|---|
| ⭐ **`lag(col, n)`** / **`lead(col, n)`** | Previous / next row — deltas, gap detection |
| `first_value` / `last_value` | Partition boundaries |
| `nth_value(col, n)` | The nth row |
| `cume_dist` / `percent_rank` | Distribution |

```python
# period-over-period change
df.withColumn("prev", lag("revenue", 1).over(w)) \
  .withColumn("change_pct", (col("revenue") - col("prev")) / col("prev") * 100)
```

⚠️ **`last_value` with the default frame returns the current row**, not the partition's last — the frame ends at `currentRow`. You need an explicit frame to `unboundedFollowing`.

---

## ⚠️ Performance

⭐ **Every window with a `partitionBy` triggers a shuffle**, partitioned by those keys.

| Risk | Mitigation |
|---|---|
| ⭐ **Skew on the partition key** | AQE skew handling; check max vs. median task time |
| ⚠️ **No `partitionBy` at all** | ⚠️ **Everything moves to a single partition** — fine for small data, fatal otherwise |
| Multiple different windows | Each may shuffle — reuse one `Window` where possible |
| Spill in the window stage | More shuffle partitions |

> [`../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../../de-associate/06-troubleshooting/03-skew-shuffle-spill.md)

⭐ **`Window.orderBy("x")` with no `partitionBy` is a single-partition operation** — a global sort onto one executor. Almost always a bug at scale.

---

## SQL equivalents

```sql
SELECT
  region, order_date, revenue,
  row_number() OVER (PARTITION BY region ORDER BY order_date)  AS rn,
  sum(revenue) OVER (PARTITION BY region ORDER BY order_date
                     ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running,
  lag(revenue) OVER (PARTITION BY region ORDER BY order_date)  AS prev
FROM sales
QUALIFY rn <= 10;
```

⭐ **`QUALIFY` filters on a window result** without a subquery — the tidiest form of top-N-per-group.

---

## 🔑 Remember

- Three parts: **`partitionBy` · `orderBy` · frame**
- ⭐ **`row_number`** unique · **`rank`** skips · **`dense_rank`** doesn't
- ⭐ **`row_number()` for dedup** — `rank()` returns ties and breaks it
- ⭐⭐ **Default frame with `orderBy` = running total; without = whole partition.** Adding an `orderBy` silently changes the result
- ⭐ **`rowsBetween` = physical rows; `rangeBetween` = ordering values** (ties count as one). `RANGE` is the default
- ⚠️ **`last_value` returns the current row** under the default frame
- **`lag`/`lead`** for period-over-period and gap detection
- ⚠️⭐ **Every `partitionBy` window shuffles**; ⚠️ **no `partitionBy` = single partition**
- ⭐ **`QUALIFY`** filters window results without a subquery

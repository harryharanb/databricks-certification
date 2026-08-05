# 3.3 — Joins & Unions ⭐

> **Objective:** Combine DataFrames with operations such as **inner join, left join, broadcast join, multiple keys, cross join, union, and union all**.

The objective enumerates seven variants **by name** — each is fair game.

---

## Join types ⭐

| Join | Returns |
|---|---|
| **INNER** *(default)* | "The rows that have **matching values in both** table references" |
| **LEFT OUTER** | All left rows + matches from the right; **NULL** where no match |
| **RIGHT OUTER** | All right rows + matches from the left; **NULL** where no match |
| **FULL OUTER** | "All values from **both** relations, appending **NULL** on the side that does not have a match" |
| **LEFT SEMI** | Values from the **left** that **have a match** on the right — ⭐ **no right-side columns returned** |
| **LEFT ANTI** | Values from the **left** that have **no match** on the right |
| **CROSS** | ⭐ The **Cartesian product** of two relations |

> ⭐ **LEFT SEMI vs. INNER:** semi join returns **only left-side columns** and **never duplicates left rows**, even if multiple right rows match. It's a filter, not a combine.
>
> ⭐ **LEFT ANTI** is the "find rows in A that aren't in B" join — the standard tool for detecting missing/new records.

---

## PySpark join syntax

```python
df_joined = df_order.join(
    df_customer,
    on = df_order["o_custkey"] == df_customer["c_custkey"],
    how = "inner")
```

**`how` values:** `inner` (default) · `left` / `left_outer` · `right` / `right_outer` · `outer` / `full` / `full_outer` · `left_semi` · `left_anti` · `cross`

### Complex join conditions

```python
df_complex_joined = df_order.join(
    df_customer,
    on = ((df_order["o_custkey"] == df_customer["c_custkey"]) &
          (df_order["o_totalprice"] > 500000)),
    how = "inner")
```

### Multiple keys ⭐

**Same column names on both sides** — pass a list; the join columns are **not duplicated**:

```python
df_joined = df_a.join(df_b, on=["region", "order_date"], how="inner")
```

**Different column names** — use an explicit condition:

```python
df_joined = df_a.join(
    df_b,
    on = (df_a["region"] == df_b["reg"]) & (df_a["order_date"] == df_b["dt"]),
    how = "inner")
```

> ⭐ **`on=["col1","col2"]` (list of strings) deduplicates the join columns.** An explicit boolean condition keeps **both** copies — a classic source of ambiguous-column errors.

### Cross join

```python
df_cross = df_a.crossJoin(df_b)
```

---

## SQL join syntax

```sql
SELECT *
FROM orders o
INNER JOIN customers c
  ON o.custkey = c.custkey;
```

### `ON` vs. `USING`

| Clause | Behavior |
|---|---|
| **`ON <boolean expr>`** | Matches by an arbitrary expression |
| **`USING (col, ...)`** | "Matches the rows by comparing equality for a list of columns **which must exist in both relations**" — the join column appears **once** |

```sql
SELECT * FROM orders JOIN customers USING (custkey);
```

### NATURAL and LATERAL

- **`NATURAL JOIN`** — automatically matches **all columns with identical names**. ⚠️ Convenient but fragile: adding a column upstream silently changes the join.
- **`LATERAL JOIN`** — enables **correlated subqueries** in the join.

### ⚠️ The cross-join trap

> "**Omitting join criteria converts any join type into a CROSS JOIN behavior.**"

Forget the `ON` clause and you get a **Cartesian product** — the classic cause of a job that suddenly runs for hours. If a scenario describes an unexpectedly exploding row count, suspect a missing join condition.

---

## Broadcast joins ⭐

**What it is:** when one side of a join is small, Spark **broadcasts a full copy to every executor**, so the large side never has to shuffle. Shuffling is the expensive part of a join, so this is a large win — when it applies.

### Automatic

Spark broadcasts automatically when a table is estimated to be under the threshold:

| Property | Default | Notes |
|---|---|---|
| **`spark.sql.autoBroadcastJoinThreshold`** | **10 MB** | ⭐ Named in the exam objective. **Set to `-1` to disable** broadcast joins |
| `spark.databricks.adaptive.autoBroadcastJoinThreshold` | **30 MB** | The **AQE runtime** threshold on Databricks |

> ⭐ Two thresholds: the **static planner** one (`spark.sql.…`, 10 MB) and the **AQE runtime** one (`spark.databricks.adaptive.…`, 30 MB). AQE can convert a sort-merge join into a broadcast hash join **at runtime**, after seeing real statistics.

### Explicit hint

```python
from pyspark.sql.functions import broadcast

df_large.join(broadcast(df_small), on="key", how="inner")
```

```sql
SELECT /*+ BROADCAST(c) */ *
FROM orders o JOIN customers c ON o.custkey = c.custkey;
```

### When it helps / hurts

| | |
|---|---|
| ✅ **Use when** | One side is **small** (dimension table, lookup); avoids shuffling the large side |
| ❌ **Avoid when** | Both sides are large — broadcasting a big table **OOMs the executors** |

---

## Union vs. Union All ⭐

```python
df_appended = df_a.union(df_b)
```

| Operation | Behavior |
|---|---|
| **PySpark `union()`** | ⭐ **Keeps duplicates** — behaves like SQL `UNION ALL` |
| **PySpark `unionAll()`** | Deprecated alias of `union()` — **same behavior** |
| **PySpark `unionByName()`** | Matches columns **by name** rather than position |
| **SQL `UNION`** | ⭐ **Removes duplicates** |
| **SQL `UNION ALL`** | ⭐ **Keeps duplicates** |

> ⭐⭐ **The single most testable gotcha in this file:** PySpark's `union()` does **NOT** remove duplicates — it matches SQL's `UNION ALL`. SQL's bare `UNION` **does** deduplicate. To deduplicate in PySpark: `df_a.union(df_b).distinct()`.

### Column matching

- **`union()`** resolves columns **by position** — the schemas must line up in order
- **`unionByName()`** resolves **by name**, and accepts `allowMissingColumns=True`

```python
df_a.unionByName(df_b, allowMissingColumns=True)
```

---

## 🔑 Remember

- Seven join types: **inner (default) · left/right/full outer · left semi · left anti · cross**
- ⭐ **LEFT SEMI** returns **only left columns**, no duplication — a filtering join
- ⭐ **LEFT ANTI** = rows in the left with **no match** on the right
- **CROSS = Cartesian product**; ⚠️ **omitting join criteria turns any join into a cross join**
- PySpark: `df1.join(df2, on=..., how=...)`; **`how="inner"` is the default**
- ⭐ **`on=["a","b"]` (list) deduplicates join columns**; a boolean condition keeps both copies
- SQL **`USING (col)`** returns the join column **once**; **`ON`** takes any expression
- **`NATURAL JOIN`** auto-matches same-named columns — fragile
- ⭐ **Broadcast join** ships a small table to every executor → **no shuffle of the large side**
- ⭐ **`spark.sql.autoBroadcastJoinThreshold` default 10 MB**; **`-1` disables** broadcasting
- AQE's runtime threshold is **`spark.databricks.adaptive.autoBroadcastJoinThreshold`, 30 MB**
- Hint syntax: **`broadcast(df)`** / **`/*+ BROADCAST(t) */`**
- ⭐⭐ **PySpark `union()` KEEPS duplicates (= SQL `UNION ALL`)** · **SQL `UNION` REMOVES them**
- **`unionByName()`** matches by name, not position

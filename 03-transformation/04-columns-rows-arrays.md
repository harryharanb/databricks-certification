# 3.4 — Columns, Rows & Arrays

> **Objective:** Manipulate columns, rows, and table structures by **adding, dropping, splitting, renaming column names, applying filters, and exploding arrays**.

---

## Adding columns

```python
df.withColumn("balance_flag", col("c_acctbal") > 1000)
df.withColumn("ingest_date", current_date())
df.withColumn("full_name", concat_ws(" ", col("first"), col("last")))
```

⚠️ `withColumn` **replaces** the column if the name already exists.

**Adding several at once** (more efficient than chaining many `withColumn` calls):

```python
df.withColumns({
    "order_id": col("order_id").cast("bigint"),
    "amount":   col("amount").cast("decimal(10,2)"),
})
```

SQL:
```sql
ALTER TABLE t ADD COLUMN new_col STRING;
```

---

## Dropping columns

```python
df.drop("col_a")
df.drop("col_a", "col_b")     # multiple
```

SQL:
```sql
ALTER TABLE t DROP COLUMN col_a;
SELECT * EXCEPT (col_a, col_b) FROM t;   -- exclude in a query
```

> ⭐ **`SELECT * EXCEPT (...)`** is the SQL way to drop columns from a result set — handy with wide tables.

---

## Renaming columns

```python
df.withColumnRenamed("old_name", "new_name")
```

Several at once:
```python
df.withColumnsRenamed({"old_a": "new_a", "old_b": "new_b"})
```

SQL:
```sql
ALTER TABLE t RENAME COLUMN old_name TO new_name;
SELECT col_a AS new_name FROM t;          -- alias in a query
```

---

## Splitting columns ⭐

`split(str, pattern)` returns an **ARRAY**:

```python
from pyspark.sql.functions import split, col

df.withColumn("name_parts", split(col("full_name"), " "))
```

**Extract specific pieces by index** (arrays are **0-based** in PySpark):

```python
df = (df
  .withColumn("first_name", split(col("full_name"), " ").getItem(0))
  .withColumn("last_name",  split(col("full_name"), " ").getItem(1)))
```

`[0]` also works: `split(col("full_name"), " ")[0]`

SQL — ⚠️ **`split` in SQL returns a 1-based array**:

```sql
SELECT
  split(full_name, ' ')[0] AS first_name,   -- SQL array indexing is 0-based
  element_at(split(full_name, ' '), 1) AS first_name_alt  -- element_at is 1-based
FROM t;
```

> ⭐ **Index gotcha:** array subscript `[...]` is **0-based**; the `element_at()` function is **1-based**. Mixing them up is a classic error.

Related string functions: `substring()` · `regexp_extract()` · `concat_ws()` · `trim()` · `upper()` / `lower()`

---

## Filtering rows

```python
df.filter(col("status") == "F")
df.where(col("status") == "F")                          # identical
df.filter((col("nation") == 20) & (col("bal") > 1000))  # AND
df.filter(col("region").isin("EAST", "WEST"))
df.filter(col("email").isNull())
df.filter(col("email").isNotNull())
df.filter(col("name").like("A%"))
df.filter(col("amount").between(100, 500))
```

> Use **`&` `|` `~`**, parenthesize each condition. See `02-dataframe-basics.md`.

---

## Exploding arrays ⭐⭐

**`explode(collection)`** — "Returns a set of rows by **un-nesting** `collection`." One input row with an N-element array becomes **N output rows**.

### With arrays

```sql
SELECT * FROM explode(array(10, 20)) AS t(elem);
-- 10
-- 20
```

The resulting column is named **`col`** by default.

### With maps

Explode on a map produces **two columns: `key` and `value`** — one row per pair:

```sql
SELECT * FROM explode(map(1, 'a', 2, 'b')) AS t(num, val);
-- (1, 'a')
-- (2, 'b')
```

### PySpark

```python
from pyspark.sql.functions import explode

df_flat = df.withColumn("item", explode(col("items")))
df_flat = df.select("order_id", explode(col("items")).alias("item"))
```

### ⭐ The variants — memorize this table

| Function | NULL / empty input | Position index |
|---|---|---|
| **`explode()`** | ⭐ **Produces NO rows** — "If `collection` is `NULL` no rows are produced" | ❌ |
| **`explode_outer()`** | ⭐ **Produces one row with NULL** | ❌ |
| **`posexplode()`** | No rows | ✅ Includes the **position index** |
| **`posexplode_outer()`** | One row with NULL | ✅ |

> ⭐⭐ **The exam-relevant consequence:** `explode()` **silently drops rows** whose array is null or empty. If a scenario says "rows disappeared after flattening," the fix is **`explode_outer()`**.

### Syntax note

Modern Databricks (**DBR 12.2+**) invokes `explode` as a **table reference**; earlier versions used it in a `SELECT` list or via `LATERAL VIEW`:

```sql
-- legacy
SELECT o.id, e.item FROM orders o LATERAL VIEW explode(o.items) e AS item;
```

---

## Navigating nested structures

### Structs — dot notation

```python
df.select(col("user_info.dob"), col("address.city"))
```
```sql
SELECT user_info.dob, address.city FROM t;
```

Flatten every field of a struct:
```sql
SELECT user_info.* FROM t;
```

### JSON strings — the `:` operator

```sql
SELECT raw:store.bicycle.price::double  FROM t;   -- nested + cast
SELECT raw:store['bicycle']             FROM t;   -- brackets = case-SENSITIVE
SELECT raw:store.fruit[0]               FROM t;   -- array index, 0-based
SELECT raw:store.book[*].isbn           FROM t;   -- all elements' subfield
SELECT raw:`zip code`                   FROM t;   -- backticks for special chars
```

| Detail | Behavior |
|---|---|
| Return type | ⭐ **Always STRING** unless explicitly cast |
| Cast simple types | **`::`** operator |
| Cast complex types | **`from_json()`** |
| Dot notation | Case-**insensitive** |
| Bracket notation | ⭐ Case-**sensitive** |
| JSON `null` | Becomes SQL `null`, **not** the string `"null"` |
| **`[*]`** | ⭐ Works **only in JSON path expressions after `:`** — not on native ARRAY or VARIANT columns |

```sql
SELECT from_json(raw:store.bicycle, 'price double, color string') FROM t;
```

### Higher-order functions

> "A higher-order function **takes an array, implements how that array is processed**, and dictates the computation result. It **delegates to a lambda function** how to process each item in the array."

```sql
SELECT transform(prices, p -> p * 1.1)      AS adjusted FROM t;
SELECT filter(items, i -> i.qty > 0)        AS in_stock FROM t;
SELECT aggregate(nums, 0, (acc, x) -> acc + x) AS total FROM t;
```

> ⭐ **Higher-order functions operate on arrays *without exploding them*** — use them when you want to keep one row per record.

---

## 🔑 Remember

- **`withColumn`** adds/replaces · **`withColumns`** (dict) adds several
- **`drop("a","b")`** takes multiple; SQL: ⭐ **`SELECT * EXCEPT (a, b)`**
- **`withColumnRenamed`** / **`withColumnsRenamed`** (dict)
- ⭐ **`split(col, pattern)` returns an ARRAY**; index with `.getItem(0)` or `[0]`
- ⭐ **Array subscript `[...]` is 0-based; `element_at()` is 1-based**
- Filters: `isin`, `isNull`, `isNotNull`, `like`, `between`; use **`&` `|` `~`**
- ⭐⭐ **`explode()` on an array → one row per element**, column named **`col`**
- ⭐ **`explode()` on a MAP → two columns, `key` and `value`**
- ⭐⭐ **`explode()` produces NO rows for NULL/empty — `explode_outer()` emits one NULL row**
- **`posexplode()`** adds the **position index**
- DBR 12.2+ uses `explode` as a **table reference**; legacy used **`LATERAL VIEW`**
- Structs → **dot notation**; JSON strings → ⭐ **`:` operator, always returns STRING**
- **`::`** casts simple types · **`from_json()`** casts complex types
- ⭐ **Brackets are case-sensitive, dots are case-insensitive** in JSON paths
- **Higher-order functions (`transform`, `filter`, `aggregate`) process arrays without exploding**

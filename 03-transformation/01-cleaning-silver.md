# 3.1 — Bronze → Silver: Cleaning & Standardizing

> **Objective:** Implement data cleaning by **reading bronze tables with PySpark/SQL**, **cleaning nulls**, **standardizing data types**, and **writing to new silver tables**.

---

## The silver-layer job

Recall from Domain 1 what the silver layer is responsible for:

- **Schema enforcement**
- **Data deduplication**
- **Normalization**
- Resolving **null values and late-arriving data**
- Structuring data into "a more consumable format for downstream processing"

This file covers **nulls and types**; dedup is in `05-dedup-aggregation.md`.

---

## Reading a bronze table

```python
df_bronze = spark.table("catalog.schema.bronze_customers")
```

```sql
SELECT * FROM catalog.schema.bronze_customers;
```

Reading a file directly instead:

```python
df_csv = (spark.read
  .format("csv")
  .option("header", True)
  .option("inferSchema", True)
  .load(volume_file_path))
```

> Remember from Domain 2: bronze data ingested from **JSON/CSV/XML arrives as STRING** unless `inferColumnTypes` was set. **Type standardization is the silver layer's job.**

---

## Cleaning nulls — the `.na` methods ⭐

| Operation | Syntax |
|---|---|
| **Drop rows with nulls** | `df.na.drop()` |
| **Fill nulls with a value** | `df.na.fill("0", subset=["c_acctbal"])` |
| **Replace values** | `df.na.replace([""], ["UNKNOWN"], subset=["c_phone"])` |

```python
# Drop any row containing a null
df_no_nulls = df_customer.na.drop()

# Fill nulls in one column
df_filled = df_customer.na.fill("0", subset=["c_acctbal"])

# Replace empty strings with a sentinel
df_clean = df_customer.na.replace([""], ["UNKNOWN"], subset=["c_phone"])
```

> ⭐ **`subset=` limits the operation to specific columns.** Without it, `na.drop()` drops a row if **any** column is null — usually too aggressive.

### `na.drop()` variants

| Call | Behavior |
|---|---|
| `df.na.drop()` | Drop row if **any** column is null (`how="any"`, the default) |
| `df.na.drop(how="all")` | Drop only if **all** columns are null |
| `df.na.drop(subset=["col"])` | Only consider the listed columns |

### SQL equivalents

```sql
-- filter out nulls
SELECT * FROM bronze WHERE acctbal IS NOT NULL;

-- fill nulls
SELECT coalesce(acctbal, 0) AS acctbal FROM bronze;

-- null-safe replacement
SELECT nvl(phone, 'UNKNOWN') AS phone FROM bronze;
```

> **`coalesce(a, b)`** returns the first non-null argument — the SQL workhorse for null filling.

---

## Standardizing data types ⭐

```python
from pyspark.sql.functions import col
from pyspark.sql.types import StringType

df_casted = df_customer.withColumn("c_custkey", col("c_custkey").cast(StringType()))
```

Cast with a **type string** instead of a type object — usually more readable:

```python
df = (df
  .withColumn("order_id",   col("order_id").cast("bigint"))
  .withColumn("order_date", col("order_date").cast("date"))
  .withColumn("amount",     col("amount").cast("decimal(10,2)")))
```

SQL:

```sql
SELECT
  CAST(order_id   AS BIGINT)        AS order_id,
  CAST(order_date AS DATE)          AS order_date,
  CAST(amount     AS DECIMAL(10,2)) AS amount
FROM bronze_orders;
```

> ⚠️ **ANSI SQL is enabled by default on serverless** — a failed cast **errors** rather than returning null. `try_cast()` returns null instead of failing.

---

## Writing to a silver table

```python
df_silver.write.saveAsTable("catalog.schema.silver_customers")
```

With a mode:

```python
df_silver.write.mode("overwrite").saveAsTable("catalog.schema.silver_customers")
```

| Mode | Behavior |
|---|---|
| `errorifexists` | Default — fails if the table exists |
| `append` | Adds rows |
| `overwrite` | Replaces the table contents |
| `ignore` | No-op if the table exists |

Writing to files instead:

```python
(df.write
  .format("csv")
  .mode("overwrite")
  .save(file_path))
```

SQL:

```sql
CREATE OR REPLACE TABLE catalog.schema.silver_customers AS
SELECT ... FROM catalog.schema.bronze_customers;
```

---

## A complete bronze → silver pattern

```python
from pyspark.sql.functions import col, trim, upper

df_silver = (
    spark.table("cat.sch.bronze_orders")
      # 1. standardize types
      .withColumn("order_id",   col("order_id").cast("bigint"))
      .withColumn("order_date", col("order_date").cast("date"))
      .withColumn("amount",     col("amount").cast("decimal(10,2)"))
      # 2. normalize text
      .withColumn("region", upper(trim(col("region"))))
      # 3. handle nulls
      .na.fill({"amount": 0})
      .na.drop(subset=["order_id"])
      # 4. deduplicate
      .dropDuplicates(["order_id"])
)

df_silver.write.mode("overwrite").saveAsTable("cat.sch.silver_orders")
```

> **The canonical order:** cast → normalize → handle nulls → deduplicate → write.

---

## Chaining transformations

```python
df_chained = (
    df_order.filter(col("o_orderstatus") == "F")
      .groupBy(col("o_orderpriority"))
      .agg(count(col("o_orderkey")).alias("n_orders"))
      .sort(col("n_orders").desc()))
```

> Transformations are **lazy** — nothing executes until an **action** (`count()`, `display()`, `write`, `collect()`) triggers it.

---

## 🔑 Remember

- Silver = **schema enforcement, dedup, normalization, nulls, late-arriving data**
- Read a table with **`spark.table("cat.sch.tbl")`**
- Null handling: ⭐ **`df.na.drop()` · `df.na.fill()` · `df.na.replace()`**
- ⭐ **`subset=` restricts to specific columns**; `na.drop()` defaults to `how="any"`
- SQL nulls: **`coalesce()`** (first non-null), `nvl()`, `IS NOT NULL`
- Cast with **`col("x").cast("bigint")`** or `.cast(StringType())`
- ⚠️ **ANSI mode on by default** → bad casts **error**; use **`try_cast()`** for null-on-failure
- Write with **`.write.mode(...).saveAsTable("cat.sch.tbl")`**; modes: **errorifexists (default), append, overwrite, ignore**
- Pattern: **cast → normalize → nulls → dedup → write**
- Transformations are **lazy**; actions trigger execution

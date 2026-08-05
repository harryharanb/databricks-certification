# 3.2 — DataFrame Fundamentals

> **Objectives:** reading bronze tables with PySpark/SQL · manipulating columns and rows.

A DataFrame is "a **two-dimensional labeled data structure with columns of potentially different types**" — like a spreadsheet or SQL table, built on RDDs for distributed processing.

---

## Creating DataFrames

**From literal values:**
```python
df_children = spark.createDataFrame(
  data = [("Mikhail", 15), ("Zaky", 13), ("Zoya", 8)],
  schema = ['name', 'age'])
```

**With an explicit DDL schema:**
```python
df1 = spark.createDataFrame(data,
  schema="Year int, First_Name STRING, County STRING, Sex STRING, Count int")
```

**From a Unity Catalog table:**
```python
df_customer = spark.table('samples.tpch.customer')
```

**From files:**
```python
df_csv = (spark.read
  .format("csv")
  .option("header", True)
  .option("inferSchema", True)
  .load(volume_file_path))

# shorthand
df_csv = spark.read.csv(path, header=True, inferSchema=True, sep=",")
```

---

## Selecting columns

Three equivalent styles:

```python
df_customer.select(col("c_custkey"), col("c_acctbal"))   # Column objects
df_customer.select("c_custkey", "c_acctbal")             # strings
df_customer.selectExpr("c_custkey as key", "round(c_acctbal)")  # SQL expressions
```

> ⭐ **`selectExpr()`** lets you write SQL expressions — including aliases and function calls — inside a select.

---

## Filtering rows

```python
df_customer.filter(col("c_custkey") == 412449)
df_customer.where(col("c_custkey") == 412449)      # identical
```

**`.filter()` and `.where()` do exactly the same thing** — `where` is the SQL-friendly alias.

**Multiple conditions** — each must be parenthesized:

```python
df_customer.filter((col("c_nationkey") == 20) & (col("c_acctbal") > 1000))
```

| Operator | Meaning |
|---|---|
| `&` | AND |
| `\|` | OR |
| `~` | NOT |

> ⚠️ Use `&` `\|` `~`, **not** Python's `and` `or` `not`. And **parenthesize each condition** — Python's operator precedence will bite you otherwise.

---

## Adding & modifying columns

```python
df_flag = df_customer.withColumn("balance_flag", col("c_acctbal") > 1000)
```

`withColumn(name, expression)` — if `name` already exists, it's **replaced**.

---

## Renaming columns

```python
df_renamed = df_flag.withColumnRenamed("balance_flag", "balance_flag_renamed")
```

---

## Dropping columns

```python
df.drop("balance_flag_renamed")
df.drop("c_phone", "balance_flag_renamed")   # multiple at once
```

---

## Sorting

```python
df_customer.orderBy(col("c_acctbal"))              # ascending (default)
df_customer.sort(col("c_custkey").desc())          # descending
df_customer.orderBy(col("c_acctbal").desc(), col("c_custkey").asc())
```

**`orderBy()` and `sort()` are equivalent.**

---

## Limiting & displaying

```python
display(df_sorted.limit(10))
```

- **`display()`** — Databricks-specific rich rendering
- **`show()`** — plain text
- **`limit(n)`** — a *transformation* returning a DataFrame
- **`take(n)` / `head(n)`** — *actions* returning a list of Rows

---

## Writing out

```python
df.write.saveAsTable("catalog.schema.table")
df.write.mode("overwrite").saveAsTable(f"{catalog}.{schema}.{table}")

(df.write
  .format("json")
  .mode("overwrite")
  .save("/tmp/json_data"))
```

---

## Mixing SQL and Python

```python
spark.sql(f"SELECT * FROM {path_table}.{table_name}")
```

Any DataFrame can be registered as a temp view and queried with SQL:

```python
df.createOrReplaceTempView("my_view")
spark.sql("SELECT region, count(*) FROM my_view GROUP BY region")
```

> ⚠️ **Global temp views are not supported on serverless** (Domain 1).

---

## Transformations vs. actions ⭐

| | Examples | Behavior |
|---|---|---|
| **Transformations** | `select`, `filter`, `withColumn`, `join`, `groupBy`, `orderBy`, `limit`, `distinct` | **Lazy** — build a plan, execute nothing |
| **Actions** | `count()`, `collect()`, `show()`, `display()`, `take()`, `write` | **Trigger execution** of the plan |

> ⭐ This is why an expensive-looking chain returns instantly and then the `display()` takes a minute. And why `collect()` on a large DataFrame OOMs the **driver** (Domain 1: size up the driver).

---

## 🔑 Remember

- DataFrame = **two-dimensional labeled structure**, built on RDDs
- Create with **`spark.createDataFrame()`**, **`spark.table()`**, **`spark.read...`**
- Select three ways: `select(col(...))`, `select("name")`, ⭐ **`selectExpr("SQL expr")`**
- ⭐ **`.filter()` and `.where()` are identical**; **`.orderBy()` and `.sort()` are identical**
- ⭐ Multiple conditions use **`&` `|` `~`** with **each condition parenthesized**
- **`withColumn`** adds *or replaces* · **`withColumnRenamed`** renames · **`drop`** takes multiple names
- **`display()`** is the Databricks renderer
- ⭐ **Transformations are lazy; actions trigger execution**
- `collect()` pulls to the **driver** — a driver-OOM risk

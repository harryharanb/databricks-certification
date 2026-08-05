# Domain 3 — Self-Check

**22% of the exam — the heaviest domain.** Answer without looking. Miss more than four → reread `CHEATSHEET.md`.

---

## Cleaning & DataFrames

1. Name the three `.na` methods and what each does.
2. What does `subset=` do, and what's the default `how` for `na.drop()`?
3. What SQL function returns the first non-null argument?
4. ANSI mode is on. A cast fails. What happens, and what function returns null instead?
5. List the four write modes and the default.
6. What's the difference between `.filter()` and `.where()`? Between `.orderBy()` and `.sort()`?
7. Why must you use `&`/`|`/`~` instead of `and`/`or`/`not`, and what else must you do?
8. Transformations vs. actions — which are lazy? Give three examples of each.

## Joins & unions

9. Name all seven join types.
10. What does LEFT SEMI return that INNER doesn't — and what doesn't it return?
11. What's LEFT ANTI used for?
12. What happens if you write a join with no join criteria?
13. What's the difference between `on=["a","b"]` and an explicit boolean condition?
14. In SQL, how do `ON` and `USING` differ in the output columns?
15. What is a broadcast join, and what problem does it solve?
16. What is `spark.sql.autoBroadcastJoinThreshold`'s default, and how do you disable broadcasting?
17. ⭐ Does PySpark's `union()` remove duplicates? Does SQL's `UNION`?
18. What does `unionByName()` do differently from `union()`?

## Columns, rows, arrays

19. What does `split()` return, and how do you get the first element?
20. Array subscript `[...]` — 0-based or 1-based? What about `element_at()`?
21. What does `explode()` produce from an array? From a map?
22. ⭐ What happens to a row whose array is NULL under `explode()`? How do you keep it?
23. What does `posexplode()` add?
24. How do you access a nested struct field? A field inside a JSON string column?
25. What type does the `:` operator return, and how do you cast to a struct?
26. Are JSON path brackets case-sensitive? Are dots?
27. What's the advantage of higher-order functions over `explode`?

## Dedup & aggregation

28. ⭐ What's the difference between `distinct()` and `dropDuplicates()`?
29. How do you deterministically keep the newest row per key?
30. Difference between `count("*")` and `count("col")`?
31. ⭐ What algorithm does `approx_count_distinct` use, and when would you choose it?
32. Are `mean()` and `avg()` different? Do they include nulls?
33. ⭐ What's the difference between `summary()` and `describe()`?
34. What statistics does `summary()` return by default?
35. `row_number` vs. `rank` vs. `dense_rank` on ties?

## Tuning

36. What does `spark.sql.shuffle.partitions` control, its default, and its Databricks-specific value?
37. ⭐ What's the difference between `spark.default.parallelism` and `spark.sql.shuffle.partitions`?
38. Driver OOM after `collect()` — more workers or bigger driver?
39. Name the four things AQE does. Is it on by default?
40. ⭐ A join has one task taking 10 minutes while others take 30 seconds. What's the first thing to check?
41. Which Spark configs can you set on serverless? Can you set executor memory?
42. What Spark UI signal indicates skew?

## Gold layer objects

43. ⭐ For each of view / materialized view / streaming table / table: does it store data, and when is it computed?
44. Which is fastest to query? Which is always freshest? Which costs nothing to store?
45. What privileges do you need to create a view? What do you need to *update* its definition?
46. Name the two auto-refresh clauses for a materialized view.
47. ⭐ What compute runs a materialized view refresh, and how is it billed?
48. What's required on Delta sources for MV incremental refresh?
49. Name four materialized view limitations.
50. A streaming table's query was edited but old rows are unchanged. Why, and what's the fix?

## Data quality

51. ⭐ Which table constraints are enforced, and which are informational only?
52. What four kinds of functions are banned in a `CHECK` constraint?
53. ⭐ Name the three expectation actions, their Python decorators and SQL clauses, and what each does to invalid records.
54. ⭐ Which expectation action is the default, and what does it do with bad records?
55. What three things can't appear in an expectation constraint?
56. Which dataset types support expectations?
57. What's the practical trade-off between a `CHECK` constraint and an expectation with `DROP ROW`?

---

<details>
<summary><strong>Answers</strong></summary>

1. **`na.drop()`** removes rows with nulls, **`na.fill()`** substitutes a value, **`na.replace()`** swaps specified values.
2. `subset=` **restricts the operation to listed columns**. Default is **`how="any"`** — drop the row if *any* column is null.
3. **`coalesce()`**
4. It **errors** (ANSI mode). **`try_cast()`** returns null instead.
5. **`errorifexists` (default)**, `append`, `overwrite`, `ignore`.
6. **No difference** in either pair — they're aliases.
7. Python's `and`/`or`/`not` don't work on Column objects. You must also **parenthesize each condition** because of operator precedence.
8. **Transformations are lazy**: `select`, `filter`, `withColumn`, `join`, `groupBy`, `distinct`, `limit`. **Actions trigger execution**: `count()`, `collect()`, `display()`, `show()`, `write`.
9. **INNER, LEFT OUTER, RIGHT OUTER, FULL OUTER, LEFT SEMI, LEFT ANTI, CROSS.**
10. LEFT SEMI returns left rows that **have a match**, **without duplicating** them when multiple right rows match — and it returns **no right-side columns**.
11. Finding rows in the left that have **no match** on the right — detecting missing/new records.
12. **Any join type becomes a CROSS JOIN** — a Cartesian product.
13. `on=["a","b"]` **deduplicates the join columns** (one copy in output). An explicit boolean condition **keeps both copies**, risking ambiguous-column errors.
14. **`USING (col)`** returns the join column **once**; **`ON`** accepts any expression and keeps both sides' columns.
15. Spark **broadcasts a full copy of a small table to every executor** so the large side **doesn't need to shuffle** — shuffling being the expensive part of a join.
16. **10 MB**. Set it to **`-1`** to disable.
17. ⭐ **No** — PySpark's `union()` **keeps duplicates** (it behaves like SQL `UNION ALL`). **SQL's `UNION` does remove them.**
18. `unionByName()` matches columns **by name**; `union()` matches **by position**. `unionByName` also accepts `allowMissingColumns=True`.
19. An **ARRAY**. Use `.getItem(0)` or `[0]`.
20. Subscript **`[...]` is 0-based**; **`element_at()` is 1-based**.
21. From an array: **one row per element**, column named **`col`**. From a map: **two columns, `key` and `value`**, one row per pair.
22. ⭐ **No rows are produced** — the row disappears. Use **`explode_outer()`** to emit one row with NULL.
23. The **position index** of each element.
24. Struct: **dot notation** (`user_info.dob`). JSON string: the **`:` operator** (`raw:store.bicycle`).
25. ⭐ **STRING**, always, unless cast. Use **`from_json()`** for structs/arrays (and **`::`** for simple types).
26. **Brackets are case-sensitive; dots are case-insensitive.**
27. They **process arrays without exploding them** — one row per record is preserved.
28. ⭐ **`distinct()` compares all columns and can't take a subset.** **`dropDuplicates(["col"])` can take a subset of columns.** With no arguments they're identical.
29. A window: `row_number().over(Window.partitionBy(key).orderBy(col("updated_at").desc()))`, then filter `rn == 1`.
30. **`count("*")` counts all rows including nulls**; **`count("col")` counts only non-null values** in that column.
31. ⭐ **HyperLogLog.** Choose it for **high-cardinality distinct counts where exactness isn't required** — far faster and less memory than exact `countDistinct`.
32. **They're aliases — identical.** Both **ignore nulls**.
33. ⭐ **`summary()` includes percentiles (25%, 50%, 75%) and accepts custom statistics; `describe()` does not.**
34. **count, mean, stddev, min, 25%, 50%, 75%, max.**
35. **`row_number`** → always unique (1,2,3,4). **`rank`** → ties share, then **skips** (1,2,2,4). **`dense_rank`** → ties share, **no skip** (1,2,2,3).
36. Partitions produced by a **shuffle** (joins, groupBy, orderBy). Default **200**; Databricks supports **`auto`** (the default on serverless).
37. ⭐ **`spark.default.parallelism` applies to the RDD API; `spark.sql.shuffle.partitions` applies to DataFrame/SQL shuffles.** The latter is the one that matters on Databricks.
38. **Bigger driver** — the driver holds notebook state, the SparkContext, and `collect()` results.
39. **Dynamic join strategy switching, partition coalescing, skew join handling, empty relation detection.** **Yes, on by default.**
40. ⭐ **Data skew** — confirm **AQE skew join handling is enabled** (`spark.sql.adaptive.skewJoin.enabled`). Salting is the manual fallback.
41. Only six: `spark.databricks.execution.timeout`, `spark.sql.legacy.timeParserPolicy`, `spark.sql.session.timeZone`, `spark.sql.shuffle.partitions`, `spark.sql.ansi.enabled`, `spark.sql.files.maxPartitionBytes`. ⚠️ **No — executor/driver memory cannot be set on serverless.**
42. **Max task time far exceeding the median** (also large max shuffle read vs. median).
43. **View** — doesn't store, computed **on every query**. **Materialized view** — stores, computed **on refresh** (incrementally). **Streaming table** — stores, computed **on refresh, new rows only, appended**. **Table** — stores, computed **on write**.
44. Fastest to query: **materialized view**. Always freshest: **view**. No storage cost: **view**.
45. Create: **`USE CATALOG`** on the catalog, **`USE SCHEMA` and `CREATE TABLE`** on the schema, **`SELECT`** on referenced objects. Update the definition: ⭐ **you must be the OWNER — `MANAGE` alone is insufficient.**
46. **`TRIGGER ON UPDATE`** and **`SCHEDULE CRON '...'`**.
47. ⭐ An **automatically created serverless pipeline**, billed as **serverless Lakeflow pipelines DBUs**, **independent of the SQL warehouse**. Cost scales with **data volume, not warehouse size**.
48. **Row tracking enabled** on the Delta source tables.
49. Any four: **no time travel**, **no CLONE**, **no identity columns/surrogate keys**, **can't read change data feed from them**, row tracking required, seconds/minutes latency (not ms), not all computations support incremental processing, UDF changes may go undetected, `REFRESH` privilege needed for non-admins.
50. Refreshes are **incremental** and only evaluate new rows; definition changes don't reprocess history. Fix: **`REFRESH STREAMING TABLE <name> FULL;`**
51. ⭐ **Enforced: `NOT NULL` and `CHECK`.** **Informational only (not enforced): `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`.**
52. **User-defined functions, aggregate functions, window functions, and functions returning multiple rows.**
53. ⭐ **warn** — `@dp.expect` / `EXPECT` → **invalid records are written to the target**, metrics tracked. **drop** — `@dp.expect_or_drop` / `ON VIOLATION DROP ROW` → **records excluded**. **fail** — `@dp.expect_or_fail` / `ON VIOLATION FAIL UPDATE` → **pipeline halts, transaction rolls back**.
54. ⭐ **warn** is the default, and it **still writes the invalid records** to the target — it only reports.
55. **Custom Python functions, external service calls, and subqueries.**
56. **Streaming tables, materialized views, and temporary views.**
57. ⭐ A **`CHECK` constraint fails the entire write** on a single bad row. An **expectation with `DROP ROW` quarantines just the bad records** and lets the pipeline continue — usually preferable for continuous ingestion.

</details>

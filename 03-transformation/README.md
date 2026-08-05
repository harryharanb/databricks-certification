# Domain 3 — Data Transformation and Modeling

**Weight: 22% · ~10 of 45 questions** — the heaviest domain on the exam.

## Official objectives

1. Implement **data cleaning** by reading bronze tables with PySpark/SQL, **cleaning nulls, standardizing data types**, and writing to new **silver** tables.
2. **Combine DataFrames** with operations such as inner join, left join, **broadcast join**, multiple keys, cross join, **union, and union all**.
3. **Manipulate columns, rows, and table structures** by adding, dropping, **splitting**, renaming column names, applying filters, and **exploding arrays**.
4. Perform **data deduplication** operations and **aggregate** operations on DataFrames, such as count, **approximate count distinct**, and mean, **summary**.
5. Understand the basic **tuning parameters** (`spark.sql.shuffle.partitions`, `spark.default.parallelism`, `spark.executor/driver.memory`, `spark.sql.autoBroadcastJoinThreshold`) and **re-measure the performance**.
6. Understand the difference between, and how to build, **Gold layer objects** such as **materialized views, views, streaming tables, and tables** for BI and analytics teams in Unity Catalog.
7. Apply **data quality checks and validation rules** to ensure reliable Silver and Gold datasets.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Bronze → Silver cleaning | [`01-cleaning-silver.md`](01-cleaning-silver.md) | 1 |
| 2 | DataFrame fundamentals | [`02-dataframe-basics.md`](02-dataframe-basics.md) | 1, 3 |
| 3 | Joins & unions ⭐ | [`03-joins-unions.md`](03-joins-unions.md) | 2 |
| 4 | Columns, rows & arrays | [`04-columns-rows-arrays.md`](04-columns-rows-arrays.md) | 3 |
| 5 | Deduplication & aggregation | [`05-dedup-aggregation.md`](05-dedup-aggregation.md) | 4 |
| 6 | Tuning parameters ⭐ | [`06-tuning-parameters.md`](06-tuning-parameters.md) | 5 |
| 7 | Gold layer objects ⭐⭐ | [`07-gold-layer-objects.md`](07-gold-layer-objects.md) | 6 |
| 8 | Data quality & validation | [`08-data-quality.md`](08-data-quality.md) | 7 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## Where the questions concentrate

At ~10 questions this is the biggest single block on the exam. The objectives are unusually specific — they **name individual functions and config properties**, which means questions can be equally specific. Prioritize:

1. **Gold layer objects** (file 07) — "understand the difference between" view / materialized view / streaming table / table is a comparison question waiting to happen.
2. **Joins** (file 03) — the objective enumerates seven join/union variants by name.
3. **Tuning parameters** (file 06) — four config properties are named explicitly in the objective. Know what each does and its default.
4. **Named functions** — `approx_count_distinct`, `summary`, `explode`, `split`, `dropDuplicates`. If the objective names it, it's fair game.

## Suggested study order

1. **Foundations:** 01 → 02 (PySpark/SQL mechanics)
2. **The named operations:** 03 → 04 → 05
3. **Performance:** 06
4. **Modeling & reliability:** 07 → 08
5. `CHEATSHEET.md`, then `SELF-CHECK.md`

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [PySpark basics](https://docs.databricks.com/aws/en/pyspark/basics) · [DataFrames tutorial](https://docs.databricks.com/aws/en/getting-started/dataframes)
- [SQL JOIN reference](https://docs.databricks.com/aws/en/sql/language-manual/sql-ref-syntax-qry-select-join) · [explode](https://docs.databricks.com/aws/en/sql/language-manual/functions/explode)
- [Adaptive Query Execution](https://docs.databricks.com/aws/en/optimizations/aqe) · [Spark configuration](https://docs.databricks.com/aws/en/spark/conf)
- [Materialized views](https://docs.databricks.com/aws/en/ldp/concepts/materialized-views) · [Standalone materialized views](https://docs.databricks.com/aws/en/ldp/dbsql/materialized) · [Create views](https://docs.databricks.com/aws/en/views/create-views) · [Streaming tables](https://docs.databricks.com/aws/en/tables/streaming)
- [Table constraints](https://docs.databricks.com/aws/en/tables/constraints) · [Pipeline expectations](https://docs.databricks.com/aws/en/ldp/expectations)
- [Query JSON strings](https://docs.databricks.com/aws/en/semi-structured/json) · [Database objects](https://docs.databricks.com/aws/en/database-objects/)

# 🔁 Domain 3 — Pre-Exam Cheat Sheet

**22% · ~10 questions — the heaviest domain.** Read this in the last 5 minutes.

---

## Numbers & defaults ⭐

| Fact | Value |
|---|---|
| `spark.sql.shuffle.partitions` | **200** (`auto` on Databricks/serverless) |
| `spark.sql.autoBroadcastJoinThreshold` | **10 MB** · **`-1` disables** |
| `spark.databricks.adaptive.autoBroadcastJoinThreshold` | **30 MB** (AQE runtime) |
| `spark.sql.adaptive.advisoryPartitionSizeInBytes` | **64 MB** |
| `coalescePartitions.minPartitionSize` | **1 MB** |
| `skewJoin.skewedPartitionFactor` | **5** |
| `skewJoin.skewedPartitionThresholdInBytes` | **256 MB** |
| `spark.sql.files.maxPartitionBytes` (serverless) | **128 MB** |
| `spark.databricks.execution.timeout` | **9000 s** |
| `approx_count_distinct` default `rsd` | **~5%** |
| PK/FK constraints require | **DBR 13.3 LTS+** |

---

## Cleaning (bronze → silver)

- Nulls: **`df.na.drop()` · `df.na.fill()` · `df.na.replace()`**; ⭐ **`subset=`** limits columns
- `na.drop()` default is **`how="any"`**
- SQL: **`coalesce()`** = first non-null · `nvl()` · `IS NOT NULL`
- Cast: **`col("x").cast("bigint")`**; ⚠️ **ANSI on by default → bad casts ERROR**; **`try_cast()`** returns null
- Write: `.write.mode(...).saveAsTable()`; modes **errorifexists (default) · append · overwrite · ignore**
- Order: **cast → normalize → nulls → dedup → write**
- ⭐ **Transformations lazy, actions trigger execution**

## DataFrame basics

- ⭐ **`.filter()` == `.where()`** · **`.orderBy()` == `.sort()`**
- Multiple conditions: **`&` `|` `~`**, **each parenthesized**
- **`selectExpr("a as b, round(c)")`** for SQL expressions
- `withColumn` **replaces** if the name exists

## Joins & unions ⭐⭐

| Join | Returns |
|---|---|
| **INNER** (default) | Matches in both |
| **LEFT/RIGHT/FULL OUTER** | All from that side + NULLs |
| ⭐ **LEFT SEMI** | Left rows **with** a match — **left columns only, no duplication** |
| ⭐ **LEFT ANTI** | Left rows with **no** match |
| **CROSS** | **Cartesian product** |

- ⚠️ **Omitting join criteria turns any join into a CROSS JOIN**
- ⭐ **`on=["a","b"]` (list) deduplicates join columns**; boolean condition keeps both copies
- SQL **`USING (col)`** → column appears **once**
- **Broadcast** = ship small table to all executors, **no shuffle of the large side**
- Hints: **`broadcast(df)`** · **`/*+ BROADCAST(t) */`**
- ⭐⭐ **PySpark `union()` KEEPS duplicates (= SQL `UNION ALL`)** · **SQL `UNION` REMOVES them**
- **`unionByName()`** matches by name, not position

## Columns, rows, arrays

- ⭐ **`split()` returns an ARRAY**; **subscript `[0]` is 0-based, `element_at()` is 1-based**
- SQL drop columns: ⭐ **`SELECT * EXCEPT (a, b)`**
- ⭐⭐ **`explode()` array → one row per element, column named `col`**
- ⭐ **`explode()` MAP → two columns: `key` and `value`**
- ⭐⭐ **`explode()` drops NULL/empty rows · `explode_outer()` emits one NULL row**
- **`posexplode()`** adds position index
- Structs → **dot notation** · JSON strings → **`:` operator** (⭐ **always STRING** unless cast)
- **`::`** casts simple, **`from_json()`** casts complex
- ⭐ **JSON brackets = case-SENSITIVE, dots = case-insensitive**
- **`transform`/`filter`/`aggregate`** = higher-order functions, **no explode needed**

## Dedup & aggregation ⭐

- ⭐⭐ **`distinct()` = all columns only** · **`dropDuplicates(["col"])` = subset**
- Surviving row is **non-deterministic** → use **`row_number()` over a window**
- ⭐ **`count("*")` counts nulls · `count("col")` doesn't** · `df.count()` is an **action**
- ⭐ **`approx_count_distinct` = HyperLogLog**, fast/cheap, `rsd` ~5% — for high-cardinality distinct counts
- ⭐ **`mean()` == `avg()`**, both ignore nulls
- ⭐ **`summary()` HAS percentiles (25/50/75) and takes custom stats · `describe()` does NOT**
- `summary()` defaults: **count, mean, stddev, min, 25%, 50%, 75%, max**
- **`collect_list`** keeps dupes · **`collect_set`** doesn't
- ⭐ **`row_number`** (unique) · **`rank`** (skips) · **`dense_rank`** (no skip)

## Tuning ⭐

- ⭐ **`spark.default.parallelism` → RDD** · **`spark.sql.shuffle.partitions` → DataFrame/SQL**
- **Driver memory** = notebook state, SparkContext, `collect()` results → **driver OOM = bigger driver**
- ⭐ **AQE ON by default**: **join strategy switching · partition coalescing · skew join handling · empty relation detection**
- ⭐⭐ **Skewed join → confirm AQE skew join handling is active** (salting is the fallback)
- ⭐ **Serverless supports only 6 Spark configs**: `execution.timeout`, `legacy.timeParserPolicy`, `session.timeZone`, **`shuffle.partitions`**, `ansi.enabled`, `files.maxPartitionBytes` — ⚠️ **NOT executor/driver memory**
- Measure with **Spark UI · Query Profile · Jobs run history**
- ⭐ **Max task time ≫ median = SKEW** · **spill = partitions too big**

## Gold layer objects ⭐⭐

| | Stores? | Computed | Freshness | Query speed |
|---|---|---|---|---|
| **View** | ❌ | **Every query** | ⭐ Always current | ⚠️ Slowest |
| **Materialized view** | ✅ | **On refresh** (incremental) | As of refresh | ⭐ Fastest |
| **Streaming table** | ✅ | On refresh (**new rows only, appends**) | As of refresh | Fast |
| **Table** | ✅ | On write | As of write | Fast |

- View = **saved query**; MV = **physically stores results**; ST = **incremental append**
- Create a view needs **`USE CATALOG` + `USE SCHEMA` + `CREATE TABLE`**
- ⭐ **Updating a view definition requires OWNERSHIP — `MANAGE` isn't enough**
- MV: **`CREATE OR REPLACE MATERIALIZED VIEW`** with **`TRIGGER ON UPDATE`** or **`SCHEDULE CRON`**; sync by default, **`ASYNC`** optional
- ⭐ **MVs & streaming tables auto-create serverless pipelines** — billed as **serverless Lakeflow pipelines DBUs**, **independent of the SQL warehouse**; **cost scales with data volume, not warehouse size**
- MV incremental refresh needs **row tracking** on Delta sources
- ⚠️ MV: **no time travel, no CLONE, no identity/surrogate keys, no CDF reads**; **seconds/minutes not milliseconds**
- ST: **`STREAM` keyword mandatory**; definition change → **`REFRESH … FULL`**
- **Volume** = non-tabular data

## Data quality ⭐⭐

**Constraints (Delta required):**

| Constraint | Enforced? |
|---|---|
| **`NOT NULL`** | ✅ |
| **`CHECK`** | ✅ |
| `PRIMARY KEY` / `FOREIGN KEY` / `UNIQUE` | ❌ **Informational only** |

- ⭐ `CHECK` = **deterministic functions only** — no UDFs, aggregates, window functions, multi-row functions
- `NOT NULL` in a struct → **parent struct must also be NOT NULL**

**Expectations (pipelines):**

| Action | Python | SQL | Behavior |
|---|---|---|---|
| ⭐ **warn** (default) | `@dp.expect` | `EXPECT` | ⚠️ **Bad records ARE written** |
| **drop** | `@dp.expect_or_drop` | `ON VIOLATION DROP ROW` | Excluded from output |
| **fail** | `@dp.expect_or_fail` | `ON VIOLATION FAIL UPDATE` | **Halts, rolls back** |

- ⭐ Only apply to **streaming tables, materialized views, temporary views**
- ⚠️ **No custom Python functions, external calls, or subqueries** in constraints
- **Continuous pipelines: fail stops the flow AND all dependent flows**
- ⭐ **`CHECK` fails the whole write; `DROP ROW` quarantines per record**

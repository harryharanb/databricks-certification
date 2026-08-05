# 3.8 — Data Quality & Validation

> **Objective:** Apply **data quality checks and validation rules** to ensure reliable **Silver and Gold** datasets.

Two mechanisms: **table constraints** (on any Delta table) and **pipeline expectations** (in Lakeflow pipelines).

---

## Part 1 — Table constraints

⚠️ **All constraints require Delta Lake.**

### Enforced constraints ⭐

These **actually block bad data**.

#### `NOT NULL`

Prevents null values in a column. Define at table creation or add later:

```sql
CREATE TABLE orders (
  order_id BIGINT NOT NULL,
  amount   DECIMAL(10,2)
);

ALTER TABLE orders ALTER COLUMN amount SET NOT NULL;
ALTER TABLE orders ALTER COLUMN amount DROP NOT NULL;
```

- ⭐ **The system verifies existing rows comply before applying the constraint**
- ⚠️ "If you specify a `NOT NULL` constraint on a column **nested within a struct, the parent struct must also be not null**"

#### `CHECK`

Requires a **boolean expression to evaluate true for each row**:

```sql
ALTER TABLE orders ADD CONSTRAINT valid_amount CHECK (amount >= 0);
ALTER TABLE orders ADD CONSTRAINT valid_date
  CHECK (order_date >= '2020-01-01');
ALTER TABLE orders DROP CONSTRAINT valid_amount;
```

> A `CHECK` expression "can use **any SQL functions in Spark that always return the same result when given the same argument values**" — i.e. **deterministic functions only**.

⭐ **Not allowed in a `CHECK`:**
- **User-defined functions**
- **Aggregate functions**
- **Window functions**
- **Functions returning multiple rows**

### Informational constraints ⚠️

**Primary key, foreign key, and unique constraints are NOT enforced.** They exist for **documentation and query optimization**.

| Constraint | Notes |
|---|---|
| **PRIMARY KEY** | ⚠️ **Not enforced.** Unity Catalog + Delta, **DBR 13.3 LTS+** |
| **FOREIGN KEY** | ⚠️ **Not enforced.** Must reference a primary key or unique constraint elsewhere. DBR 13.3 LTS+ |
| **UNIQUE** | ⚠️ **Not enforced.** Public preview; multiple per table allowed; **nullable unique columns treat nulls as distinct** |

> ⭐⭐ **The single most testable fact here:** on Databricks, **`PRIMARY KEY` and `FOREIGN KEY` are informational only — they do not prevent duplicate or orphaned rows.** If a scenario needs actual enforcement, the answer is a **`CHECK`/`NOT NULL` constraint** or a **pipeline expectation**, never a primary key.

### Enforced vs. informational — summary

| Constraint | Enforced? |
|---|---|
| **`NOT NULL`** | ✅ **Yes** |
| **`CHECK`** | ✅ **Yes** |
| `PRIMARY KEY` | ❌ No |
| `FOREIGN KEY` | ❌ No |
| `UNIQUE` | ❌ No |

---

## Part 2 — Pipeline expectations ⭐⭐

> Expectations are **optional clauses in pipeline dataset declarations** that "apply data quality checks on **each record** passing through a query" using **SQL Boolean statements."

### Three components

1. **A name** — unique per dataset (e.g. `valid_customer_age`)
2. **A constraint to evaluate** — a SQL conditional evaluated per record
3. **An action on invalid records** — warn, drop, or fail

### ⭐⭐ The three actions — memorize this table

| Action | Python | SQL | Behavior |
|---|---|---|---|
| ⭐ **warn** *(default)* | `@dp.expect` | `EXPECT` | **Invalid records are WRITTEN to the target**; metrics tracked |
| **drop** | `@dp.expect_or_drop` | `EXPECT ... ON VIOLATION DROP ROW` | **Invalid records excluded** from output; drop count logged |
| **fail** | `@dp.expect_or_fail` | `EXPECT ... ON VIOLATION FAIL UPDATE` | ⭐ **Pipeline halts; transaction rolls back** |

> ⭐⭐ **The default (`expect`) still writes the bad records.** It only *reports*. If a scenario says "invalid records must not reach the table," the answer is **`expect_or_drop`**, not `expect`.

### Syntax

**Python — single:**
```python
@dp.expect("valid_timestamp", "timestamp > '2012-01-01'")
```

**SQL — single:**
```sql
CONSTRAINT valid_timestamp EXPECT (timestamp > '2012-01-01')
```

**Python — multiple grouped:**
```python
valid_pages = {"valid_count": "count > 0", "valid_current_page": "current_page IS NOT NULL"}

@dp.expect_all(valid_pages)
```

Variants: `@dp.expect_all` · `@dp.expect_all_or_drop` · `@dp.expect_all_or_fail`

**SQL — multiple:**
```sql
CONSTRAINT constraint1 EXPECT (expr1),
CONSTRAINT constraint2 EXPECT (expr2)
```

**With actions:**
```sql
CONSTRAINT valid_amount EXPECT (amount >= 0) ON VIOLATION DROP ROW,
CONSTRAINT has_id       EXPECT (id IS NOT NULL) ON VIOLATION FAIL UPDATE
```

### Constraint expression rules ⚠️

Constraints must be **valid SQL** but **cannot include**:
- **Custom Python functions**
- **External service calls**
- **Subqueries**

Allowed examples: simple comparisons (`price >= 0`) · SQL functions (`year(transaction_date) >= 2020`) · `CASE` statements · boolean combinations with `AND`/`OR`.

### Failure behavior

- **Triggered pipelines:** one flow failure **does not cascade**
- **Continuous pipelines:** failure "**stops the flow, all dependent flows**"

### ⚠️ Limitations

- ⭐ Expectations apply **only to streaming tables, materialized views, and temporary views**
- Metrics unavailable when: no expectations defined, unsupported operators used, or no target updates
- **Incompatible with `AUTO CDC FROM SNAPSHOT`**

---

## Constraints vs. expectations ⭐

| | **Table constraints** | **Pipeline expectations** |
|---|---|---|
| **Where** | Any Delta table | ⭐ **Only** streaming tables, MVs, temp views (in pipelines) |
| **On violation** | ⭐ **Write fails** (`NOT NULL`, `CHECK`) | **Warn / drop / fail** — your choice |
| **Granularity** | Whole write rejected | ⭐ **Per record** |
| **Observability** | — | ⭐ **Quality metrics tracked and logged** |
| **Bad-record salvage** | ❌ Write just fails | ✅ Drop them and keep going |

> ⭐ **The trade-off:** a `CHECK` constraint **fails the entire write** on one bad row. An expectation with `DROP ROW` **quarantines the bad rows and keeps the pipeline running**. For continuous ingestion, expectations are usually the better tool.

---

## Where quality checks belong

| Layer | Typical checks |
|---|---|
| **Bronze** | Minimal — preserve raw fidelity. `_rescued_data` catches schema surprises (Domain 2) |
| ⭐ **Silver** | The main gate: **NOT NULL on keys, valid ranges, dedup, referential sanity, type conformance** |
| **Gold** | Business-rule validation, aggregate sanity checks |

---

## 🔑 Remember

- ⚠️ **All constraints require Delta Lake**
- ⭐⭐ **Enforced: `NOT NULL` and `CHECK`.** **Informational only: `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`**
- `NOT NULL`: **existing rows are verified** before the constraint applies; nested-in-struct requires the **parent struct also NOT NULL**
- ⭐ `CHECK` allows only **deterministic** functions — **no UDFs, aggregates, window functions, or multi-row functions**
- PK/FK need **UC + Delta, DBR 13.3 LTS+**; **nullable UNIQUE treats nulls as distinct**
- ⭐⭐ Expectation actions: **warn (default, `expect` — writes bad records!) · drop (`expect_or_drop`) · fail (`expect_or_fail`, rolls back)**
- SQL forms: **`EXPECT (...)`** · **`ON VIOLATION DROP ROW`** · **`ON VIOLATION FAIL UPDATE`**
- Multiple: **`@dp.expect_all`** / comma-separated `CONSTRAINT` clauses
- ⚠️ Constraints **can't use custom Python functions, external calls, or subqueries**
- ⭐ Expectations apply **only to streaming tables, materialized views, and temporary views**
- **Continuous pipelines: a fail stops the flow and all dependent flows**; triggered pipelines don't cascade
- ⭐ **`CHECK` fails the whole write; `DROP ROW` quarantines per record**

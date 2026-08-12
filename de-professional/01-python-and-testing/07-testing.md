# 1.7 — Testing and debugging ⭐⭐

> **Objective:** "Develop **unit and integration tests** using **`assertDataFrameEqual`, `assertSchemaEqual`, `DataFrame.transform`**, and testing frameworks, to ensure code correctness, **including a built-in debugger**."
>
> Source: [Testing PySpark](https://spark.apache.org/docs/latest/api/python/getting_started/testing_pyspark.html) · [`pyspark.testing`](https://spark.apache.org/docs/latest/api/python/reference/api/pyspark.testing.assertDataFrameEqual.html)

⚠️ **Entirely new.** The Associate never mentions testing. This is one of the clearest markers of a "production-grade" exam.

---

## The two assertion helpers ⭐⭐

### `assertDataFrameEqual`

Compares **data and schema** in one call.

```python
from pyspark.testing import assertDataFrameEqual

assertDataFrameEqual(actual_df, expected_df)
```

| Parameter | Default | Purpose |
|---|---|---|
| ⭐ **`checkRowOrder`** | ⭐ **`False`** | Whether row order must match |
| **`rtol`** | `1e-05` | Relative tolerance for float comparison |
| **`atol`** | `1e-08` | Absolute tolerance |

⭐ **`checkRowOrder` defaults to `False` for a good reason:** "PySpark DataFrame ordering is non-deterministic, unless explicitly sorted." A test that asserts row order without an `orderBy` is testing the scheduler, not your code.

**Float comparison** uses:

```
absolute(a - b) <= (atol + rtol * absolute(b))
```

⭐ Never assert exact equality on floats. Distributed aggregation order varies, and floating-point addition isn't associative — the same reason `SUM`/`AVG` on `DOUBLE` blocks materialized view incremental refresh.

### `assertSchemaEqual`

Compares **only schemas** — "column names, data types, and nullable property."

```python
from pyspark.testing import assertSchemaEqual

assertSchemaEqual(actual_df.schema, expected_df.schema)
```

⭐ **Use it for contract tests.** A silver table's schema is an interface for everything downstream; assert it independently of any data.

⚠️ **Nullability is part of the comparison.** A schema that's structurally right but differs on nullable will fail — usually a real signal, occasionally a nuisance.

---

## ⚠️ The memory trap

> "The `assertDataFrameEqual` function calls `.collect()` on the actual and expected DataFrames internally. This can cause memory issues with large datasets."

⭐⭐ **Both DataFrames are pulled to the driver.** Assert against **small, curated fixtures** — tens of rows, not a production table. Testing against real volume gives you a **driver OOM**, which is the failure mode from Associate Domain 6, arriving from an unexpected direction.

> [`../../de-associate/06-troubleshooting/06-cluster-diagnostics.md`](../../de-associate/06-troubleshooting/06-cluster-diagnostics.md)

---

## `DataFrame.transform` — why the objective names it ⭐

`transform` chains a named function into a DataFrame pipeline:

```python
def clean_nulls(df):
    return df.na.fill({"amount": 0}).na.drop(subset=["order_id"])

def standardize_types(df):
    return (df
        .withColumn("order_id", col("order_id").cast("bigint"))
        .withColumn("amount", col("amount").cast("decimal(12,2)")))

def normalize_region(df):
    return df.withColumn("region", upper(trim(col("region"))))

silver = (bronze
    .transform(clean_nulls)
    .transform(standardize_types)
    .transform(normalize_region))
```

⭐⭐ **This is a testability pattern, not a style preference.** Each step is a plain function taking a DataFrame and returning one — so each can be unit-tested in isolation:

```python
def test_normalize_region(spark):
    actual = spark.createDataFrame([("  us  ",)], ["region"]).transform(normalize_region)
    expected = spark.createDataFrame([("US",)], ["region"])
    assertDataFrameEqual(actual, expected)
```

A monolithic notebook cell can only be tested end-to-end. `transform` is what makes the difference — which is why the objective lists it alongside the assertion helpers.

⭐ It also pairs with the modular project structure in [`01-python-project-structure.md`](01-python-project-structure.md): transformation functions live in `src/`, tests import them, and the notebook or pipeline just wires them together.

---

## Unit vs. integration ⭐

| | **Unit test** | **Integration test** |
|---|---|---|
| Scope | One transformation function | A pipeline end to end |
| Data | ⭐ **Small in-memory fixtures** | Small **real tables** in a dev catalog |
| Asserts | `assertDataFrameEqual` on the output | Row counts, quality metrics, schema contracts |
| Runs | Every commit — fast | Post-deploy to dev |
| Compute | Local or small cluster | A real workspace |

**Integration tests fit naturally as a job task**, running after `bundle deploy --target dev` and before promotion to test — exactly the shape of the ingestion job's `verify_counts` task in [`../../lakehouse/src/ingestion/verify_counts.py`](../../lakehouse/src/ingestion/verify_counts.py).

---

## pytest structure

```python
import pytest
from pyspark.sql import SparkSession

@pytest.fixture(scope="session")
def spark():
    return SparkSession.builder.getOrCreate()   # on Databricks, already exists

def test_clean_nulls_drops_missing_order_id(spark):
    actual = spark.createDataFrame(
        [(1, 100.0), (None, 50.0)], ["order_id", "amount"]
    ).transform(clean_nulls)
    expected = spark.createDataFrame([(1, 100.0)], ["order_id", "amount"])
    assertDataFrameEqual(actual, expected)
```

⭐ **Session-scoped Spark fixture.** Creating a session per test is slow and unnecessary — on Databricks one already exists.

---

## Testing in CI

Tests belong in the bundle and run before deployment:

```yaml
- name: Unit tests
  run: pytest tests/unit -q          # no workspace needed

- name: Deploy to dev
  run: databricks bundle deploy --target dev --auto-approve

- name: Integration tests
  run: databricks bundle run integration_tests --target dev
```

⭐ **Unit tests run without a workspace** — pure DataFrame logic. Integration tests need a deployed target. That split is what keeps PR feedback fast.

> [`../../de-associate/05-cicd/07-cicd-workflow.md`](../../de-associate/05-cicd/07-cicd-workflow.md) — "automate testing with tools like pytest" is official CI/CD guidance.

---

## The built-in debugger

The objective mentions "a built-in debugger." Databricks notebooks provide an interactive debugger for stepping through Python — breakpoints, variable inspection, step over/into — in the notebook UI.

⚠️ **I could not verify the current capability details in the documentation.** Treat the debugger as: available for Python in notebooks, useful for driver-side logic, and **not a substitute for tests** — it inspects one execution, tests prevent regressions.

---

## 🔑 Remember

- ⭐⭐ **`assertDataFrameEqual`** compares **data and schema**; **`assertSchemaEqual`** compares **schema only** (names, types, **nullability**)
- ⭐ **`checkRowOrder` defaults to `False`** — DataFrame ordering is non-deterministic unless sorted
- Float comparison: **`absolute(a - b) <= (atol + rtol * absolute(b))`**, defaults `rtol=1e-05`, `atol=1e-08`
- ⚠️⭐⭐ **`assertDataFrameEqual` calls `.collect()` internally** — use **small fixtures** or you get a **driver OOM**
- ⭐⭐ **`DataFrame.transform` exists in this objective for testability** — named functions can be unit-tested in isolation
- **Unit tests: in-memory fixtures, no workspace.** **Integration tests: real tables in dev, after deploy**
- Session-scoped **pytest Spark fixture**
- ⭐ Run **unit tests before deploy, integration tests after** — keeps PR feedback fast

# 1.3 — UDFs: Python and Pandas

> **Objective:** "Develop **User-Defined Functions (UDFs)** using **Pandas/Python UDF**."

⚠️ Entirely new — the Associate never covers UDFs, except to note that **Photon doesn't accelerate them**.

---

## The types ⭐

| Type | Execution | Speed |
|---|---|---|
| **Python UDF** | ⭐ **Row at a time**, serialized per row | ⚠️ Slowest |
| ⭐ **Pandas UDF** (vectorized) | ⭐ **Batch at a time via Apache Arrow** | Much faster |
| **SQL UDF** | In the engine | ⭐ **Fastest** |

⭐⭐ **Preference order: built-in function → SQL UDF → Pandas UDF → Python UDF.** Only drop a level when the one above genuinely can't express what you need.

---

## Python UDF

```python
from pyspark.sql.functions import udf
from pyspark.sql.types import StringType

@udf(returnType=StringType())
def mask_email(email):
    if email is None:
        return None
    user, _, domain = email.partition("@")
    return f"{user[0]}***@{domain}"

df.withColumn("masked", mask_email("email"))
```

⚠️ **Every row crosses the JVM↔Python boundary individually** — serialize, call, deserialize. On millions of rows that dominates runtime.

---

## Pandas UDF ⭐

Same logic, batched through Arrow:

```python
import pandas as pd
from pyspark.sql.functions import pandas_udf

@pandas_udf("string")
def mask_email(emails: pd.Series) -> pd.Series:
    return emails.str.replace(r"(?<=.).*?(?=@)", "***", regex=True)

df.withColumn("masked", mask_email("email"))
```

⭐ **The signature is the tell:** `pd.Series → pd.Series` rather than scalar → scalar. You operate on a whole batch, so vectorized pandas/NumPy does the work instead of a Python loop.

### Variants

| Variant | Signature | For |
|---|---|---|
| **Series → Series** | `pd.Series → pd.Series` | Element-wise |
| **Iterator** | `Iterator[pd.Series] → Iterator[pd.Series]` | ⭐ Expensive one-time setup (model load) |
| **Series → Scalar** | `pd.Series → scalar` | Aggregations |
| **Grouped map** | `applyInPandas` | Whole-group transforms |

⭐ **The iterator variant is the one worth knowing:** initialise once per partition rather than per batch — the standard shape for loading an ML model or opening a connection.

---

## ⚠️ Constraints

| Constraint | Detail |
|---|---|
| ⭐⭐ **Photon** | ⚠️ **Does not accelerate UDFs** — falls back to the Spark runtime |
| ⭐ **Serverless memory** | ⚠️ **1 GB limit** for UDFs, `map`, `mapPartitions` |
| ⭐ **Serverless network** | ⚠️ **UDFs cannot access the internet** |
| **Standard access mode** | Sandboxed via Lakeguard — isolated egress |
| `CREATE FUNCTION (External)` | ⚠️ Not supported on serverless |
| Scala UDFs | ⚠️ Incompatible with higher-order functions |

> ⭐⭐ **The Photon interaction is the biggest hidden cost.** A single UDF in an otherwise Photon-accelerated query drops that stage back to the JVM engine. Sometimes rewriting a UDF as a built-in expression is worth more than any tuning.
>
> [`../../de-associate/01-platform/05-compute-types.md`](../../de-associate/01-platform/05-compute-types.md) · [`../../de-associate/01-platform/08-serverless-limitations.md`](../../de-associate/01-platform/08-serverless-limitations.md)

---

## Unity Catalog Python UDFs

UDFs can be registered as **UC securable objects**, governed like any other:

```sql
CREATE FUNCTION main.default.mask_email(email STRING)
RETURNS STRING
LANGUAGE PYTHON
AS $$
  if email is None: return None
  user, _, domain = email.partition("@")
  return f"{user[0]}***@{domain}"
$$;

GRANT EXECUTE ON FUNCTION main.default.mask_email TO `analysts`;
```

⭐ **Registered UDFs are reusable and governed** — `EXECUTE` is the privilege, and the function appears in the UC hierarchy. That's how you share masking logic across teams rather than copying it.

⚠️ **But for column masks specifically, prefer SQL UDFs.** Databricks explicitly recommends "SQL UDFs over Python implementations" for row filters and column masks → [`../../de-associate/07-governance/06-row-column-security.md`](../../de-associate/07-governance/06-row-column-security.md).

---

## When to avoid a UDF ⭐

| Instead of a UDF | Use |
|---|---|
| String manipulation | `regexp_replace`, `substring`, `concat_ws`, `split` |
| Conditionals | `CASE WHEN` / `when().otherwise()` |
| Array processing | ⭐ **Higher-order functions** — `transform`, `filter`, `aggregate` |
| Hashing / masking | ⭐ **`sha2`, `md5`, `mask`** built-ins |
| JSON parsing | `from_json`, the `:` operator, `VARIANT` |

⭐ **Built-ins are Photon-accelerated and need no serialization.** Check for one before writing a UDF — the answer is usually yes.

---

## 🔑 Remember

- ⭐⭐ Preference: **built-in → SQL UDF → Pandas UDF → Python UDF**
- **Python UDF = row at a time** (slow); ⭐ **Pandas UDF = batch via Arrow** (much faster)
- ⭐ Pandas UDF signature is **`pd.Series → pd.Series`**
- ⭐ **Iterator variant** initialises once per partition — for model loads and connections
- ⚠️⭐⭐ **Photon does not accelerate UDFs** — one UDF drops the stage to the Spark runtime
- ⚠️ **Serverless: 1 GB UDF memory limit and NO internet access**
- ⭐ UDFs can be **UC securables** governed with **`EXECUTE`**
- ⚠️ For row filters and column masks, **prefer SQL UDFs over Python**
- ⭐ **Check for a built-in first** — they're Photon-accelerated and free of serialization

# 7.2 — Compliant PII pipelines ⭐

> **Objective:** "Implement a **compliant batch & streaming pipeline** that **detects and applies masking of PII** to ensure data privacy."

Two verbs matter here: **detects** and **applies**. Detection is the part people skip.

---

## Detection ⭐

| Approach | How |
|---|---|
| ⭐ **Automatic data classification** | Unity Catalog scans and tags sensitive columns → **`system.data_classification.results`** |
| ⭐ **Governed tags** | Tag columns `pii = true`, then drive ABAC policies from the tag |
| **Pattern matching** | `regexp_like` for emails, card numbers, national IDs |
| **Schema convention** | Naming (`*_email`, `*_ssn`) — ⚠️ brittle, but cheap |

⭐⭐ **Detection plus governed tags plus ABAC is the scalable design.** Classify once, tag the column, and a single ABAC policy protects every table carrying that tag — **including tables created later**. Per-table column masks don't scale and don't cover new tables.

> [`../../de-associate/07-governance/07-abac-policies.md`](../../de-associate/07-governance/07-abac-policies.md) · [`../05-monitoring-alerting/01-system-tables.md`](../05-monitoring-alerting/01-system-tables.md)

---

## Where masking happens ⭐⭐

Two fundamentally different choices:

| | **Transform-time** (write) | **Access-time** (read) |
|---|---|---|
| Where | In the pipeline, bronze → silver | Column masks / ABAC on the table |
| Stored value | ⭐ **Already masked** | ⭐ **Raw** |
| Different fidelity per user | ❌ One version for everyone | ⭐ **Yes** |
| Reversible | ❌ (unless tokenized) | ⭐ Yes — raw data is intact |
| Compliance strength | ⭐ **Stronger** — raw never persisted downstream | Depends on access control holding |

⭐⭐ **Combine them.** Transform-time in silver so raw PII stops at bronze; access-time on top for per-audience fidelity. Neither alone is quite right — transform-time can't serve two audiences, access-time leaves raw data everywhere.

---

## Batch and streaming ⭐

Masking is a **column expression**, so the same code works in both — the only difference is the trigger:

```python
from pyspark.sql.functions import sha2, col, concat, lit, substring, when

def mask_pii(df):
    return (df
        .withColumn("email_hash", sha2(col("email"), 256))     # pseudonymize
        .withColumn("ssn_last4", concat(lit("***-**-"), substring(col("ssn"), 8, 4)))
        .drop("email", "ssn"))                                  # suppress originals

stream = (spark.readStream.format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)
    .load(BRONZE_PATH))

(stream.transform(mask_pii)                     # ⭐ same function either way
    .writeStream
    .option("checkpointLocation", CHECKPOINT)
    .trigger(availableNow=True)                 # batch; ProcessingTime for streaming
    .toTable("main.silver.users_masked"))
```

⭐ **`transform` again** — a named, testable function rather than inline logic. Masking correctness is exactly the sort of thing you want a unit test on.

> [`../01-python-and-testing/07-testing.md`](../01-python-and-testing/07-testing.md)

⚠️ **`_rescued_data` can contain raw PII.** Malformed records land there **as JSON, including their original values** — so the rescued column needs the same protection as the columns it captured. Easy to overlook.

---

## ⚠️ CDF and masking are mutually exclusive

⭐⭐ **Change Data Feed is incompatible with row filters and column masks.**

So this doesn't work:

```
   silver_users   ← column masks applied
        │
        ▼
   ⚠️ CDF for incremental downstream processing   ← NOT POSSIBLE
```

**The fix: mask downstream of the CDF boundary.**

```
   bronze (raw, tightly restricted)
        │  ⭐ CDF enabled — no masks here
        ▼
   silver (transform-time masking applied)
        │
        ▼
   gold  (+ ABAC for per-audience fidelity)
```

> [`../06-cost-performance/03-change-data-feed.md`](../06-cost-performance/03-change-data-feed.md)

---

## A compliant architecture ⭐

```
   BRONZE      raw PII · access tightly restricted · append-only
      │        ⭐ CDF enabled (no masks at this layer)
      │
      ▼
   SILVER      transform-time masking — hash / suppress
      │        raw PII does not exist beyond this point
      │
      ▼
   GOLD        + ABAC policies on governed tags
               for per-audience fidelity

   Cross-cutting:
     · gdpr_control_table drives deletion → bronze first
     · DELETE → REORG PURGE → VACUUM for real erasure
     · system.access.audit for proof
```

⚠️ **Bronze holding raw PII is a deliberate trade.** It preserves reprocessability, so it must be compensated with hard access restriction — and it's why compliance deletion targets bronze first.

> [`03-purging-retention.md`](03-purging-retention.md)

---

## 🔑 Remember

- ⭐ **Detect** with automatic data classification and **governed tags**; **`system.data_classification.results`** holds the findings
- ⭐⭐ **Tags + ABAC scale; per-table column masks don't** — and ABAC covers **tables created later**
- ⭐⭐ **Transform-time masking (stored masked) vs. access-time (stored raw)** — combine them
- ⭐ **Same masking code for batch and streaming** — only the trigger differs
- ⭐ Put masking in a **named `transform` function** so it can be unit-tested
- ⚠️⭐ **`_rescued_data` can contain raw PII** — protect it too
- ⚠️⭐⭐ **CDF is incompatible with row filters and column masks** — enable CDF at bronze, mask at silver
- ⭐ **Bronze keeps raw PII for reprocessability** — compensate with hard access control

# Professional reference notebook

One runnable notebook covering **every Professional-only topic**, with a comment on
each command saying what it does.

| Notebook | Cells | Covers |
|---|---|---|
| [`professional-reference.py`](professional-reference.py) | 144 | All 10 exam sections — 56 markdown, 57 SQL, 31 Python |

**It assumes the Associate material.** It does not repeat `spark.read`/`write`, basic
DataFrame ops, `COPY INTO`, grants, row filters or column masks — those are in
[`../../de-associate/notebooks/`](../../de-associate/notebooks/).

---

## Running it

1. Import into your workspace (or use a Git folder)
2. Attach to serverless, or any cluster on DBR 14.3 LTS+
3. Set the `catalog` / `schema` widgets — defaults are `main` / `de_pro_ref`
4. **Run all**, top to bottom

You need `CREATE SCHEMA` and `CREATE VOLUME` on a catalog. Section 0 creates
everything else. It is **idempotent** — re-run freely — and §11 drops it all.

> ⭐ **Why the SQL cells work here but not in the Associate notebook.** Section 0 runs
> `USE CATALOG` / `USE SCHEMA` via `spark.sql()`. SQL cells can't read Python widgets,
> but they *do* inherit the session's current catalog and schema — so every `%sql`
> cell below uses bare table names and still respects your widget values.

---

## ⚠️ What's runnable vs. reference

Most cells execute. These genuinely can't:

| Not runnable | Why | Where it does work |
|---|---|---|
| **`AUTO CDC`** (§1.4) | Pipeline-only — *"not supported by Apache Spark Declarative Pipelines"* | [`../01-python-and-testing/04-auto-cdc.md`](../01-python-and-testing/04-auto-cdc.md) |
| **Delta Sharing DDL** (§4.1) | Needs a second metastore / recipient | `SHOW SHARES` and `SHOW PROVIDERS` *do* run |
| **Lakehouse Federation** (§4.2) | Needs a reachable external database | `SHOW CONNECTIONS` *does* run |
| **Pipeline event logs** (§5.2) | Needs a real `pipeline_id` | a `details:` JSON drill-down *is* runnable on fake data |
| **CLI / repair-run** (§5.3, §9.1) | Shell, not notebook | — |
| **`GRANT`** on system tables, functions | Needs principals in *your* account | commented; substitute a real group |

⚠️ **Not executed against a live workspace.** Syntax-checked, compiles, and written
from the verified notes — but expect small fixes on first run.

System-table queries additionally depend on **which system schemas are enabled on
your metastore**. §5.1 opens with `SHOW SCHEMAS IN system` for exactly that reason —
run it first.

---

## Section map

| § | Topic | § | Topic |
|---|---|---|---|
| 0 | Setup & sample data | 6 | Deletion vectors, data skipping, **CDF** |
| 1 | UDFs, `transform`, **testing**, AUTO CDC | 7 | Anonymization, PII, **purging**, secrets |
| 2 | Append-only pipelines | 8 | Metadata, tags, `information_schema` |
| 3 | **Advanced windows**, quarantine | 9 | Repairs, overrides, task values |
| 4 | Delta Sharing, federation | 10 | **Clustering, CLONE, SCD2, ACID** |
| 5 | **System tables**, event logs, alerts | 11 | Cleanup |

---

## Things the notebook deliberately proves rather than states

These are cells that *demonstrate* a trap, not bullet points about it:

- **The `orderBy` gotcha** — the same `sum()` over two windows, side by side, giving a
  partition total and a running total
- **The SCD2 join trap** — two `count(*)` cells, key-only vs. validity-bounded, so you
  see the measures multiply
- **The null-payload trap** — the seeded CDC feed has a `DELETE` row with `NULL` name
  and email, so a naive soft delete visibly blanks the row
- **Quarantine completeness** — an `assert` that clean + quarantined equals the total,
  which fails if three-valued `NULL` logic swallows a row
- **`CLONE` drops UC tags** — an `information_schema.table_tags` query returning the
  source's tags and nothing for the clones
- **CDF double-counting** — `table_changes` output showing one `UPDATE` as two rows

## Not covered here

Not notebook-shaped — these stay in the markdown notes:

| Topic | Where |
|---|---|
| Bundle structure, `databricks.yml`, compute configs | [`../01-python-and-testing/01-python-project-structure.md`](../01-python-and-testing/01-python-project-structure.md) · [`../../lakehouse/`](../../lakehouse/) |
| Structured Streaming vs. declarative pipelines (the decision) | [`../01-python-and-testing/05-streaming-vs-sdp.md`](../01-python-and-testing/05-streaming-vs-sdp.md) |
| Query profile / Spark UI navigation | [`../06-cost-performance/04-query-profile.md`](../06-cost-performance/04-query-profile.md) |
| SQL Alerts setup (UI) | [`../05-monitoring-alerting/04-sql-alerts.md`](../05-monitoring-alerting/04-sql-alerts.md) — the *queries* are in §5.4 |

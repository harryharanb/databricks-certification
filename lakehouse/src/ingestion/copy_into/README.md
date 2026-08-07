# COPY INTO

A SQL command that loads files from cloud storage into a Delta table, with **exactly-once (idempotent) file processing by default**.

| File | What it shows |
|---|---|
| `a_copy_into.sql` | Idempotency proof, `force=true` breaking it, `FORMAT_OPTIONS` vs `COPY_OPTIONS`, schemaless loads, schema evolution, transform-on-load |

## The one property that matters

Run `COPY INTO` twice against the same source and **the row count does not change**. Already-loaded files are skipped. That's what makes it safe to schedule hourly.

Steps 2–4 in the script prove it, then deliberately break it with `force = 'true'` so you can see both behaviours.

## `FORMAT_OPTIONS` vs `COPY_OPTIONS`

| Clause | Controls |
|---|---|
| `FORMAT_OPTIONS` | How the **files are parsed** — `header`, `multiLine`, `inferSchema` |
| `COPY_OPTIONS` | How the **copy behaves** — `force`, `mergeSchema` |

`mergeSchema` appears in both and means slightly different things (parse-side inference vs. target-table evolution). Schema-evolving loads usually set both.

## COPY INTO vs. Auto Loader

|  | `COPY INTO` | Auto Loader |
|---|---|---|
| Interface | **SQL only** | Python + SQL |
| Scale | **Thousands** of files | **Millions/billions** |
| State tracking | In the target table | RocksDB checkpoint |
| Schema evolution | `mergeSchema` — absorbs silently | 5 modes + `_rescued_data` |
| Bad records | Not preserved | **Preserved in `_rescued_data`** |
| File discovery | Lists the source | Listing **or** file notification |
| Exactly-once | ✅ | ✅ |

## ⚠️ What changed in 2026

Databricks now recommends **streaming tables** over `COPY INTO` for SQL users:

> "For a more scalable and robust file ingestion experience, Databricks recommends that SQL users use streaming tables."

This is a genuine reversal from older guidance, where `COPY INTO` was *the* SQL ingestion answer. `COPY INTO` remains correct — and is still an explicit exam objective — for **simple, modest-volume, idempotent SQL loads**. When a scenario stresses **scale, robustness, or production**, the answer is now a streaming table (see [`../autoloader/c_streaming_table.sql`](../autoloader/c_streaming_table.sql)).

## Pick this when

- The load is **SQL-only** and modest (thousands of files, not millions)
- You want **idempotent re-runs** with no streaming machinery, no checkpoint to manage
- You need to **transform on the way in** with a subquery
- You're doing a **one-off or occasional backfill**

## Pick Auto Loader / streaming tables instead when

- File volume is **large or growing**
- You need **`_rescued_data`** so malformed records aren't lost
- You need **file notification mode** to control `LIST` costs
- You want the **five schema evolution modes** rather than blanket `mergeSchema`

## Study notes

- [`../../../../de-associate/02-ingestion/05-copy-into.md`](../../../../de-associate/02-ingestion/05-copy-into.md)
- [`../../../../de-associate/02-ingestion/10-choosing-ingestion.md`](../../../../de-associate/02-ingestion/10-choosing-ingestion.md)

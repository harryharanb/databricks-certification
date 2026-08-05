# 2.5 — `COPY INTO`

> **Objective:** Use the **`COPY INTO`** command to incrementally load files from cloud object storage (ADLS/S3/GCS) into Unity-Catalog–governed tables.

---

## What it does

A **SQL command** that "**load[s] data from a file location into a Delta table**."

**Sources:** S3 · ADLS · ABFS · GCS · **Unity Catalog volumes**
**Formats:** CSV, JSON, XML, Avro, ORC, Parquet, text, binary

---

## ⭐ Idempotency — the headline feature

> `COPY INTO` provides **"exactly-once (idempotent) file processing by default."**
>
> "Files in the source location that have **already been loaded are skipped** on subsequent runs."

This makes it **safe to schedule repeatedly without duplicating data** — that's what makes it *incremental* rather than merely batch.

---

## Syntax

```sql
COPY INTO <catalog>.<schema>.<table>
FROM '<source-path>'
FILEFORMAT = <format>
FORMAT_OPTIONS ('key' = 'value', ...)
COPY_OPTIONS  ('key' = 'value', ...)
```

| Clause | Controls |
|---|---|
| **`FORMAT_OPTIONS`** | How **files are parsed** |
| **`COPY_OPTIONS`** | How the **copy behaves** |

### Key options

| Option | Clause | Effect |
|---|---|---|
| `'multiLine' = 'true'` | FORMAT_OPTIONS | Processes **multi-line JSON** objects |
| `'mergeSchema' = 'true'` | FORMAT_OPTIONS | **Infers and evolves** the schema |
| `'mergeSchema' = 'true'` | COPY_OPTIONS | Enables **schema inference for schemaless tables** |
| `'force' = 'true'` | COPY_OPTIONS | ⚠️ **Reloads files that were already loaded** — overrides idempotency |

> ⭐ Note `mergeSchema` appears in **both** clauses and means slightly different things — parsing-side inference vs. target-table evolution. Schema-evolving loads typically set both.

### Working example (from the docs)

```sql
CREATE TABLE IF NOT EXISTS <catalog>.<schema>.booking_updates_schemaless;

COPY INTO <catalog>.<schema>.booking_updates_schemaless
FROM '/Volumes/<catalog>/<schema>/<volume>/wanderbricks/booking_updates'
FILEFORMAT = JSON
FORMAT_OPTIONS ('mergeSchema' = 'true', 'multiLine' = 'true')
COPY_OPTIONS  ('mergeSchema' = 'true');
```

Note the pattern: **create an empty table first**, then let `mergeSchema` derive the columns.

---

## `COPY INTO` vs. Auto Loader ⭐

| | **`COPY INTO`** | **Auto Loader** |
|---|---|---|
| Interface | **SQL only** | Python + SQL (via `read_files`) |
| Scale | **Thousands of files** | ⭐ **Millions/billions of files** |
| State tracking | Tracks **loaded files** in the target table | **RocksDB checkpoint** |
| Schema evolution | `mergeSchema` | **Five evolution modes** + rescued data column |
| File discovery | Lists the source | **Directory listing or file notification** |
| Exactly-once | ✅ Idempotent by default | ✅ Exactly-once by default |
| Best for | Simple, modest-volume SQL loads | Large-scale, continuous, evolving ingestion |

### ⚠️ The current Databricks recommendation

> "For a more scalable and robust file ingestion experience, Databricks recommends that **SQL users use streaming tables**" instead of `COPY INTO`.

And from the connectors page: SQL users should prefer **`CREATE STREAMING TABLE`** over `COPY INTO` for "scalable and robust ingestion."

> ⭐ **This is a change worth internalizing.** On the old exam, `COPY INTO` was *the* SQL ingestion answer. On the May 2026 exam, if a scenario emphasizes **scale, robustness, or production**, the preferred SQL answer is a **streaming table** (which uses Auto Loader underneath). `COPY INTO` remains correct for **simple, modest-volume, idempotent SQL loads** — and it's still an explicit exam objective, so know it properly.

---

## 🔑 Remember

- `COPY INTO` = **SQL command**, loads files from cloud storage **into a Delta table**
- ⭐ **Exactly-once / idempotent by default** — already-loaded files are **skipped** on re-runs
- Safe to **schedule repeatedly** without duplicates
- Sources include **Unity Catalog volumes**, not just S3/ADLS/GCS
- **`FORMAT_OPTIONS` = parsing** · **`COPY_OPTIONS` = copy behavior**
- **`mergeSchema`** appears in both clauses; **`multiLine`** for multi-line JSON
- ⭐ **`force = 'true'` overrides idempotency** and reloads everything
- Scale: **`COPY INTO` → thousands of files** · **Auto Loader → millions**
- ⭐ **Databricks now recommends streaming tables over `COPY INTO` for SQL users** who need scale and robustness

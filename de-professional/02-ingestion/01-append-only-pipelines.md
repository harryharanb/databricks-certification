# 2.1 — Append-only pipelines: batch and streaming

> **Objective:** "Create an **append-only data pipeline** capable of handling **both batch and streaming** data using Delta."

🔗 Auto Loader, `COPY INTO` and streaming tables are unchanged → [`../../de-associate/02-ingestion/`](../../de-associate/02-ingestion/). This is about the **design property** the objective names: *append-only*.

---

## Why append-only ⭐

An append-only bronze table never updates or deletes — it only adds. That gives you:

| Property | Consequence |
|---|---|
| ⭐ **Reprocessable** | Replay any downstream logic from raw data |
| ⭐ **Auditable** | The record of what arrived, and when, is intact |
| ⭐ **Streamable downstream** | Streaming reads require an append-only source |
| **Cheap writes** | No read-modify-write |

⭐⭐ **The third one is the technical constraint that forces the design.** A Spark structured stream reading a Delta table **requires the source to be append-only**. Update or delete rows in bronze and downstream streams fail — unless you set `skipChangeCommits`, which means silently ignoring those changes.

That's why bronze is described as "the single source of truth, preserving the data's fidelity, appended incrementally" — it isn't just tidy, it's what keeps streaming possible.

---

## One table, both modes ⭐

The objective asks for a pipeline handling **batch and streaming**. On Delta these aren't different tables — they're different **triggers on the same code**:

```python
stream = (spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "json")
    .option("cloudFiles.schemaLocation", SCHEMA_LOC)
    .load(SOURCE))

# BATCH — process what's here, then stop
(stream.writeStream
    .option("checkpointLocation", CHECKPOINT)
    .trigger(availableNow=True)          # ⭐ batch semantics
    .toTable(TABLE))

# STREAMING — continuous micro-batches
(stream.writeStream
    .option("checkpointLocation", CHECKPOINT)
    .trigger(processingTime="5 minutes")  # ⚠️ not on serverless
    .toTable(TABLE))
```

⭐⭐ **Identical read, identical write, identical checkpoint — only the trigger differs.** That's the answer to "handling both batch and streaming": you don't write two pipelines, you change the trigger.

⚠️ **Serverless supports `AvailableNow` only** — so on serverless, "batch" is the only mode available.

> Trigger tuning: [`../01-python-and-testing/05-streaming-vs-sdp.md`](../01-python-and-testing/05-streaming-vs-sdp.md)

---

## What breaks append-only ⚠️

| Operation | Effect |
|---|---|
| `UPDATE` / `DELETE` / `MERGE` | ⚠️ **Breaks it** — downstream streams fail |
| ⭐ **GDPR deletion** | ⚠️ Necessarily breaks it — see below |
| `OPTIMIZE` | ✅ Safe — rewrites files, doesn't change rows |
| `VACUUM` | ✅ Safe for current readers |
| Auto Loader append | ✅ |

### Handling deletes anyway ⭐

Compliance eventually forces deletes into bronze. Options:

| Approach | Trade-off |
|---|---|
| ⭐ **`skipChangeCommits`** on downstream streams | Stream survives; ⚠️ it **ignores the delete**, so downstream keeps the row |
| **Full refresh downstream** | Correct; expensive, and streaming tables lose history |
| ⭐ **Soft-delete flag, hard-delete later** | Stays append-only day to day; batch the real deletes |

> ⭐ Databricks' own GDPR guidance is **delete from bronze first, then propagate** — and notes streaming tables need either `skipChangeCommits` or a full refresh. → [`../07-security-compliance/03-purging-retention.md`](../07-security-compliance/03-purging-retention.md)

---

## Append-only and CDC ⭐

⚠️ **A CDC feed is not append-only data — but the table that lands it can be.**

```
CDC events (insert/update/delete)
        │
        ▼
   BRONZE: append every event as a ROW      ⭐ append-only
        │                                      (an event log)
        ▼
   AUTO CDC applies them to a dimension     ⚠️ not append-only
        │                                      (upserts by key)
        ▼
   downstream reads the CHANGE FEED         ⭐ because you cannot
                                               stream from an AUTO
                                               CDC target
```

⭐⭐ **Land the events append-only; apply them with `AUTO CDC` further down.** Bronze stays replayable and streamable; the dimension gets correct upsert semantics. That layering is why "you cannot stream directly from an AUTO CDC target" isn't crippling — nobody should be streaming from a dimension anyway.

> [`../01-python-and-testing/04-auto-cdc.md`](../01-python-and-testing/04-auto-cdc.md)

---

## 🔑 Remember

- ⭐⭐ **Streaming reads require an append-only source** — that's the real reason bronze is append-only
- Append-only gives **reprocessability, auditability, and streamability**
- ⭐⭐ **Batch vs. streaming is the TRIGGER, not the pipeline** — `AvailableNow` vs. `ProcessingTime`, same code
- ⚠️ **Serverless: `AvailableNow` only**
- ⚠️ `UPDATE`/`DELETE`/`MERGE` break append-only; **`OPTIMIZE` and `VACUUM` don't**
- ⭐ Deletes downstream: **`skipChangeCommits`** (ignores them), **full refresh** (expensive), or **soft-delete then batch**
- ⭐⭐ **Land CDC events append-only in bronze; apply with `AUTO CDC` downstream**

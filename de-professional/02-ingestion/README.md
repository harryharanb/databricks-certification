# §2 — Data Ingestion & Acquisition

> 🔗 **The lightest section.** Almost everything here is Associate material you already have. **Skim, confirm, move on.**

## Official objectives

1. 🔗 "Design and implement data ingestion pipelines to efficiently ingest a variety of data formats including **Delta Lake, Parquet, ORC, AVRO, JSON, CSV, XML, Text and Binary** from diverse sources such as **message buses and cloud storage**."
2. ⭐ "Create an **append-only data pipeline** capable of handling **both batch and streaming** data using Delta."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Append-only batch + streaming | [`01-append-only-pipelines.md`](01-append-only-pipelines.md) ⭐ |

## 🔗 Objective 1 is entirely covered

Nothing about ingestion formats or sources has changed between the exams. Go and refresh:

| Topic | Where |
|---|---|
| **Auto Loader** — `cloudFiles`, checkpoints, exactly-once | [`../../de-associate/02-ingestion/02-auto-loader.md`](../../de-associate/02-ingestion/02-auto-loader.md) |
| **Schema evolution** — the 5 modes, `_rescued_data` | [`../../de-associate/02-ingestion/03-schema-evolution.md`](../../de-associate/02-ingestion/03-schema-evolution.md) |
| **File detection** — directory listing vs. notification | [`../../de-associate/02-ingestion/04-file-detection-modes.md`](../../de-associate/02-ingestion/04-file-detection-modes.md) |
| **`COPY INTO`** — idempotency | [`../../de-associate/02-ingestion/05-copy-into.md`](../../de-associate/02-ingestion/05-copy-into.md) |
| **`read_files` / streaming tables** | [`../../de-associate/02-ingestion/06-streaming-tables.md`](../../de-associate/02-ingestion/06-streaming-tables.md) |
| **Message buses** — Kafka, Kinesis, Pub/Sub | [`../../de-associate/02-ingestion/01-ingestion-patterns.md`](../../de-associate/02-ingestion/01-ingestion-patterns.md) |
| **Semi-structured** — JSON, `VARIANT`, nested | [`../../de-associate/02-ingestion/09-semi-structured.md`](../../de-associate/02-ingestion/09-semi-structured.md) |
| **Choosing a method** | [`../../de-associate/02-ingestion/10-choosing-ingestion.md`](../../de-associate/02-ingestion/10-choosing-ingestion.md) |

⭐ **All formats named in the objective** — Delta, Parquet, ORC, AVRO, JSON, CSV, XML, Text, Binary — are supported by Auto Loader and `read_files`, and are covered there.

## ⚠️ The one thing to double-check

The Associate says **Lakehouse Federation is out of scope**. For the Professional it is **in scope** — but it belongs to §4, not here. Federation is *querying* external data, not ingesting it.

> [`../04-sharing-federation/03-lakehouse-federation.md`](../04-sharing-federation/03-lakehouse-federation.md)

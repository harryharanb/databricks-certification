# Domain 2 — Data Ingestion and Loading

**Weight: 21% · ~9 of 45 questions** — the second-heaviest domain.

## Official objectives

1. Enable and detail **data ingestion patterns**, including batch, streaming, and incremental loading, and import data from sources such as **local files, Lakeflow Connect standard connectors, and Lakeflow Connect managed connectors**.
2. Use the **`COPY INTO`** command to incrementally load files from cloud object storage (ADLS/S3/GCS) into Unity-Catalog–governed tables.
3. Use **Auto Loader** with **schema enforcement and schema evolution** in batch modes (for example, **directory listing or file notification**) to land data into Unity Catalog–governed tables.
4. **Configure Lakeflow Connect** to reliably ingest data from diverse enterprise sources into Unity Catalog–governed tables.
5. Use **JDBC/ODBC or REST clients** in notebooks to land data into cloud storage or directly into Unity Catalog–governed tables, usually orchestrated and scheduled with Lakeflow Jobs.
6. **Prioritize between** Auto Loader, Lakeflow Connect (standard and managed connectors), partner connectors, and other ingestion methods based on technical requirements such as **data volume, ingestion frequency, data types, and governance needs**.
7. Ingest **semi-structured and unstructured data** (for example, JSON and nested data) via Lakeflow Connect and other managed connectors into Unity Catalog–governed Delta tables.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Ingestion patterns & the ETL stack | [`01-ingestion-patterns.md`](01-ingestion-patterns.md) | 1 |
| 2 | Auto Loader core ⭐ | [`02-auto-loader.md`](02-auto-loader.md) | 3 |
| 3 | Schema inference & evolution ⭐ | [`03-schema-evolution.md`](03-schema-evolution.md) | 3 |
| 4 | File detection modes ⭐ | [`04-file-detection-modes.md`](04-file-detection-modes.md) | 3 |
| 5 | `COPY INTO` | [`05-copy-into.md`](05-copy-into.md) | 2 |
| 6 | `read_files` & streaming tables | [`06-streaming-tables.md`](06-streaming-tables.md) | 1, 2, 3 |
| 7 | Lakeflow Connect connectors | [`07-lakeflow-connect.md`](07-lakeflow-connect.md) | 1, 4 |
| 8 | JDBC / ODBC / REST | [`08-jdbc-rest.md`](08-jdbc-rest.md) | 5 |
| 9 | Semi-structured & nested data | [`09-semi-structured.md`](09-semi-structured.md) | 7 |
| 10 | **Choosing an ingestion method** ⭐⭐ | [`10-choosing-ingestion.md`](10-choosing-ingestion.md) | 6 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## Where the questions concentrate

At ~9 questions, this domain rewards depth. Based on the objective wording, expect the heaviest coverage on:

1. **Auto Loader** — files 02, 03, 04 together are the single biggest block. Schema evolution modes and the directory-listing-vs-file-notification tradeoff are the most testable facts in the whole domain.
2. **Choosing a method** (objective 6 is explicitly a "prioritize between" objective) → file 10.
3. **`COPY INTO` vs. Auto Loader vs. streaming tables** — know which one each scenario calls for.

## Suggested study order

1. **Concepts:** 01 → 02 → 03 → 04 (Auto Loader block — spend the most time here)
2. **SQL ingestion paths:** 05 → 06
3. **Managed/enterprise sources:** 07 → 08 → 09
4. **Synthesis:** 10, then `CHEATSHEET.md` and `SELF-CHECK.md`

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/) · [schema](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/schema) · [options](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/options) · [production](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/production) · [directory listing](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/directory-listing-mode) · [file notification](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/file-notification-mode) · [FAQ](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/faq)
- [COPY INTO](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/copy-into/) · [read_files](https://docs.databricks.com/aws/en/sql/language-manual/functions/read_files) · [streaming tables](https://docs.databricks.com/aws/en/tables/streaming)
- [Standard connectors](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/) · [database/CDC](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/cdc-overview) · [SaaS](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/saas-overview)
- [Add data UI](https://docs.databricks.com/aws/en/ingestion/add-data/) · [JDBC](https://docs.databricks.com/aws/en/connect/external-systems/jdbc) · [semi-structured](https://docs.databricks.com/aws/en/semi-structured/)

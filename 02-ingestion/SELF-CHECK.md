# Domain 2 — Self-Check

**21% of the exam.** Answer without looking. Miss more than four → reread `CHEATSHEET.md`.

---

## Patterns & the stack

1. Name the three ingestion patterns and which tools serve each.
2. List the three layers of the ETL stack, most managed to most custom.
3. What is Databricks' governing recommendation when choosing among those layers?
4. Standard vs. managed connectors — what's the trade-off?
5. What are the limits on uploading local files through the UI?

## Auto Loader

6. What Structured Streaming source does Auto Loader use?
7. Where does Auto Loader keep ingestion state, and what store does it use internally?
8. What happens if you change the checkpoint location?
9. What are the three options every Auto Loader stream needs?
10. On what basis does Auto Loader decide a file has already been processed?
11. What's the default of `allowOverwrites`, and what changes if you flip it?
12. Which trigger gives you "batch mode" incremental ingestion?
13. `maxFilesPerTrigger` — default value, and is it a hard or soft limit? What about `maxBytesPerTrigger`?

## Schema

14. How much data does Auto Loader sample for schema inference?
15. Which single option enables both schema inference and schema evolution?
16. What type do JSON, CSV, and XML columns infer as by default? How do you change that?
17. What happens if the source directory is empty?
18. Name all five schema evolution modes and what each does.
19. What is the default evolution mode when no schema is provided? When one *is* provided?
20. Walk through what happens under `addNewColumns` when a new column appears.
21. What three kinds of problems does `_rescued_data` capture, and what else does it store?
22. What do schema hints let you do, and do they work on nested fields?

## File detection

23. What are the two file detection modes and how does each find files?
24. Which does Databricks recommend for most workloads, and why?
25. Which AWS services does file notification mode use? What's the per-bucket limit?
26. What's the difference between "file events" and "classic" file notification mode?
27. Does either mode guarantee file processing order?
28. What happens to file notification mode if the stream runs infrequently?

## COPY INTO & streaming tables

29. What is `COPY INTO`'s default behavior on files it has already loaded?
30. What's the difference between `FORMAT_OPTIONS` and `COPY_OPTIONS`?
31. Which option overrides `COPY INTO` idempotency?
32. Roughly what scale suits `COPY INTO` vs. Auto Loader?
33. What does Databricks now recommend SQL users use instead of `COPY INTO`?
34. What keyword is mandatory in a streaming table's source query?
35. What compute runs a standalone streaming table's refresh?
36. A team edits a streaming table's query but old rows still reflect the old logic. Why, and what's the fix?
37. What's the `inferColumnTypes` default for `read_files` vs. for Auto Loader?

## Lakeflow Connect

38. Which four databases have managed CDC connectors?
39. Name the five components of a database CDC ingestion pipeline.
40. Which component runs on classic compute, and which on serverless? Why does that one need to run continuously?
41. How long is data retained in staging storage?
42. What type are destination tables for managed connectors?
43. How do SaaS connectors differ structurally from database CDC connectors?
44. Managed vs. community connectors — who maintains each?

## JDBC & semi-structured

45. Which three options parallelize a JDBC read?
46. What's the recommended ceiling for `numPartitions`?
47. Where should JDBC credentials live?
48. Name the four ways to store semi-structured data, best-to-worst on read.
49. Which storage options can't have statistics collected?
50. Queries filtering a nested JSON field are slow. What's the fix, and why?

---

<details>
<summary><strong>Answers</strong></summary>

1. **Batch** (bounded, scheduled — `COPY INTO`, JDBC), **streaming** (continuous — Structured Streaming, Kafka), **incremental** (only what's new — Auto Loader, `COPY INTO`, streaming tables, CDC).
2. **Managed connectors → Lakeflow pipelines → Structured Streaming.**
3. **"Start with the most managed layer"**, moving lower only if requirements exceed the available functionality.
4. Standard = **more customization**, you build auth/CDC/retries. Managed = **auth, CDC, edge cases, API maintenance, retries, schema evolution handled**, serverless.
5. **10 files at a time, under 2 GB total**; no zip/tar; CSV/TSV/JSON/Avro/Parquet/text.
6. **`cloudFiles`**
7. A **checkpoint location** containing a **RocksDB key-value store**.
8. You've **abandoned the previous stream and started a new one** — everything reprocesses.
9. **`cloudFiles.format`**, **`cloudFiles.schemaLocation`**, and **`checkpointLocation`**.
10. **By file path.**
11. Default **`false`** ⇒ **exactly-once**. Set to `true` and files can be reprocessed (detection switches to **last-modified timestamps**) and **you must handle duplicates yourself**.
12. **`Trigger.AvailableNow`**
13. **1000**, a **hard** limit. **`maxBytesPerTrigger` is a soft limit** and can be exceeded.
14. **The first 50 GB or 1000 files, whichever is crossed first.**
15. **`cloudFiles.schemaLocation`**
16. **STRING.** Set **`cloudFiles.inferColumnTypes = true`**.
17. **You must provide a schema** — there's no data to infer from.
18. **`addNewColumns`** (adds, then fails with `UnknownFieldException`, restart resumes) · **`addNewColumnsWithTypeWidening`** (adds + widens compatible types) · **`rescue`** (never evolves, new columns → rescued data) · **`failOnNewColumns`** (permanent failure) · **`none`** (ignores new columns).
19. **`addNewColumns`** when no schema is provided; **`none`** when a schema is provided.
20. New column appears → schema updated in the schema location → **stream fails with `UnknownFieldException`** → you restart → stream resumes with the evolved schema. The failure is by design; production handles it with job **retries**.
21. **Missing columns, type mismatches, case mismatches** — stored as **JSON**, along with the **source file path**.
22. Override **specific inferred types without supplying a full schema**, using SQL-style declarations. **Yes** — they work on structs, arrays, and maps (e.g. `user_info.dob DATE`).
23. **Directory listing** (scans/lists the input directory) and **file notification** (subscribes to cloud file events).
24. **File notification**, because directory listing **continuously lists the entire directory and significantly increases `LIST` API costs** — especially with continuous triggers.
25. **SNS** (notification) + **SQS** (queue). Limit **100 per bucket**.
26. **File events** (recommended): **one Databricks-managed queue per external location**, minimal credentials, no per-stream queue limits. **Classic**: **one queue per stream**, user-managed, elevated permissions.
27. **No** — neither mode guarantees discovery or processing order.
28. The **file event cache can expire** and Auto Loader **falls back to directory listing**. Run streams at least every **7 days**.
29. **Exactly-once / idempotent** — already-loaded files are **skipped**.
30. **`FORMAT_OPTIONS` controls file parsing**; **`COPY_OPTIONS` controls copy behavior**.
31. **`'force' = 'true'`**
32. `COPY INTO` → **thousands** of files. Auto Loader → **millions/billions**.
33. **Streaming tables** (`CREATE STREAMING TABLE`), for "a more scalable and robust file ingestion experience."
34. **`STREAM`**
35. A **pipeline is automatically created per streaming table**, running on **serverless** compute — it does **not** consume SQL warehouse compute (the warehouse only monitors).
36. Refreshes are **incremental** and only evaluate new rows; definition changes don't recalculate existing data. Fix: **`REFRESH STREAMING TABLE <name> FULL;`**
37. `read_files` → **`true`**. Auto Loader `cloudFiles.inferColumnTypes` → **`false`**.
38. **MySQL, PostgreSQL, Microsoft SQL Server, Oracle.**
39. **Connection → Ingestion gateway → Staging storage → Ingestion pipeline → Destination tables.**
40. **Gateway = classic** compute; **ingestion pipeline = serverless**. The gateway runs continuously to **capture changes before change logs are truncated** in the source.
41. **30 days** — automatically purged.
42. **Streaming tables** (Delta tables with extra support for incremental processing).
43. SaaS connectors have **three components and no gateway** — connection, ingestion pipeline, destination tables — so they're **fully serverless**.
44. **Managed = built and fully supported by Databricks.** **Community = built and maintained by the community.**
45. **`partitionColumn`**, **`lowerBound`/`upperBound`**, **`numPartitions`**.
46. **50.**
47. In **secrets**, not in the JDBC URL.
48. **Structs** (best read, supports stats/data skipping) → **`VARIANT`** (recommended for most JSON, DBR 15.3+) → **maps/arrays** (balanced, ~500 fields) → **JSON strings** (worst read — full parse every query).
49. **Maps and arrays**, and **fields inside JSON strings**.
50. **Extract the field into its own column.** Stats collection, partitioning, and clustering are **not available for fields within JSON strings or maps**.

</details>

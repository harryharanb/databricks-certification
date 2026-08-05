# Practice Exam 2

**45 questions · 90 minutes · no notes**

Record your answers before checking [`exam-2-answers.md`](exam-2-answers.md).

---

### Question 1 **[OFFICIAL]**

A data engineer requires rapid iteration on pipelines while maintaining reliable rollbacks after bad ingests, ensuring audit trails for regulatory compliance, and providing consistent access to a single source of truth for both AI and BI workloads.

Which strategy should the data engineer use to meet these requirements?

A. DBFS CSV storage with manual file versioning and nightly copies for rollback.
B. Delta Lake ACID transactions and time travel, governed by Unity Catalog for consistent access and lineage.
C. Cloud object storage only, with ad hoc SQL queries for recovery and governance.
D. Ephemeral in-memory DataFrames for audit trails and BI distribution.

---

### Question 2

A team runs a nightly production ETL job. They currently use an all-purpose cluster that a developer starts manually each evening.

What should the data engineer recommend to reduce cost?

A. Enable Photon on the all-purpose cluster
B. Move the job to jobs compute, which terminates when the job ends and has a lower DBU rate
C. Add the cluster to an instance pool
D. Increase the auto-termination timeout

---

### Question 3

A data engineer creates an instance pool to reduce cluster startup times for frequently-run short jobs.

Which statement about pool billing is correct?

A. Idle instances in the pool incur no charges of any kind
B. Databricks does not charge DBUs while instances are idle in the pool, but the cloud provider still bills for the instances
C. Databricks charges DBUs for idle instances but the cloud provider does not bill
D. Both DBU and cloud provider charges apply to idle pooled instances

---

### Question 4 **[OFFICIAL]**

A data engineer is building downstream pipelines to consume Databricks audit logs from a customer-owned S3 bucket. Before implementing schema inference and checkpointing, they want to understand the delivery format, typical ingestion latency, and whether files may be overwritten.

What is Databricks audit log storage behavior?

A. Files are delivered as JSON with typical event logging under 15 minutes after delivery begins, and new deliveries can overwrite existing files
B. Files are delivered as CSV with sub-minute latency guarantees, and overwrites never occur once a file is written to preserve immutability
C. Files are delivered as Parquet with eventual consistency beyond 24 hours, and overwrites are disabled to simplify streaming ingestion
D. Files are delivered as JSON with delivery on a weekly batch cadence, and overwrites replace prior content completely without appending

---

### Question 5

A data engineer must configure Auto Loader so that new columns are added automatically **and** compatible type changes (such as `int` to `long`) are handled without failing.

Which `cloudFiles.schemaEvolutionMode` should they use?

A. `addNewColumns`
B. `addNewColumnsWithTypeWidening`
C. `rescue`
D. `failOnNewColumns`

---

### Question 6

A data engineer sets up Auto Loader on a directory containing no files yet, intending to process files as they arrive.

What happens?

A. Auto Loader infers an empty schema and proceeds
B. Auto Loader requires a schema to be provided, because there is no data to infer from
C. Auto Loader waits indefinitely until the first file arrives, then infers
D. Auto Loader defaults all columns to STRING

---

### Question 7

How much data does Auto Loader sample when performing schema inference?

A. The first 10 files
B. The first 50 GB or 1000 files, whichever limit is crossed first
C. The entire source directory
D. A random 1% sample of files

---

### Question 8

A data engineer needs to configure file notification mode for Auto Loader on Amazon S3.

Which AWS services does Auto Loader use?

A. EventBridge and Lambda
B. SNS for notification and SQS for the queue
C. Kinesis Data Streams and Firehose
D. CloudTrail and CloudWatch

---

### Question 9

A data engineer wants to load JSON files containing multi-line objects into a Delta table using `COPY INTO`, and needs the schema inferred automatically for a table created without columns.

Which options are required?

A. `FORMAT_OPTIONS ('multiLine' = 'true', 'mergeSchema' = 'true')` and `COPY_OPTIONS ('mergeSchema' = 'true')`
B. `COPY_OPTIONS ('force' = 'true')` only
C. `FORMAT_OPTIONS ('inferSchema' = 'true')` only
D. No options are needed; `COPY INTO` handles both automatically

---

### Question 10

A team needs an ingestion approach for a source system with **no** managed Lakeflow Connect connector available — a proprietary REST API.

What is the idiomatic Databricks pattern?

A. Write a custom Spark data source in Scala
B. Call the API from a notebook, land the raw JSON in a Unity Catalog volume, then ingest incrementally with Auto Loader, all scheduled with a Lakeflow Job
C. Use Lakehouse Federation to query the API directly
D. Use `COPY INTO` with the API endpoint as the source path

---

### Question 11

Which statement about Lakeflow Connect managed connectors and community connectors is correct?

A. Both are built and fully supported by Databricks
B. Managed connectors are built and fully supported by Databricks; community connectors are built and maintained by the community
C. Community connectors run on serverless; managed connectors run on classic compute
D. Community connectors are the recommended default

---

### Question 12

A data engineer uses `read_files` in a streaming table definition and is surprised that column types are inferred as actual types rather than strings, unlike their Auto Loader pipeline.

What explains the difference?

A. `read_files` always reads Parquet, which is self-describing
B. `read_files` defaults `inferColumnTypes` to `true`, while Auto Loader's `cloudFiles.inferColumnTypes` defaults to `false`
C. Streaming tables always enforce a schema
D. The difference is caused by ANSI mode being enabled

---

### Question 13

A data engineer needs to store semi-structured JSON where the schema evolves rapidly, but query performance on read must be reasonable. The runtime is DBR 15.4 LTS.

What should they use?

A. Store as a JSON string column and query with the `:` operator
B. Store using the `VARIANT` type
C. Store as a MAP with 500 fields
D. Store as separate JSON files without a table

---

### Question 14

A data engineer needs to return only the rows from the left table that have **no** matching row in the right table.

Which join should they use?

A. LEFT OUTER JOIN
B. LEFT SEMI JOIN
C. LEFT ANTI JOIN
D. FULL OUTER JOIN

---

### Question 15

A data engineer writes a join in SQL but omits the `ON` clause. The job runs for hours and produces an enormous result.

What happened?

A. The join defaulted to an inner join with no matches
B. Omitting join criteria converts any join type into a CROSS JOIN, producing a Cartesian product
C. Spark inferred the join keys from column names
D. The query failed silently and returned cached results

---

### Question 16

A data engineer joins two DataFrames on two shared column names and wants the join columns to appear only once in the output.

Which approach achieves this?

A. `df_a.join(df_b, on=(df_a["k1"] == df_b["k1"]) & (df_a["k2"] == df_b["k2"]))`
B. `df_a.join(df_b, on=["k1", "k2"])`
C. `df_a.crossJoin(df_b)`
D. `df_a.unionByName(df_b)`

---

### Question 17

A data engineer needs to split a `full_name` column on a space and extract the first element in PySpark.

Which expression is correct?

A. `substring(col("full_name"), 1, 1)`
B. `split(col("full_name"), " ").getItem(0)`
C. `element_at(split(col("full_name"), " "), 0)`
D. `explode(split(col("full_name"), " "))`

---

### Question 18

A data engineer applies `explode()` to a **map** column.

What is produced?

A. One column named `col`, with one row per entry
B. Two columns named `key` and `value`, with one row per key-value pair
C. A single struct column preserving the map
D. An error — `explode()` works only on arrays

---

### Question 19

Which Gold-layer object stores data and refreshes by evaluating **only new rows that have arrived since the last update**, appending them?

A. A standard view
B. A materialized view
C. A streaming table
D. A temporary view

---

### Question 20

A team edits the query behind a streaming table to remove a filter. After refreshing, previously filtered-out historical rows still do not appear.

What is required?

A. Drop and recreate the streaming table
B. `REFRESH STREAMING TABLE <name> FULL;`
C. Restart the SQL warehouse
D. Nothing — the next scheduled refresh will backfill automatically

---

### Question 21

A pipeline must **stop immediately and roll back** if any record violates a critical data quality rule.

Which expectation should the data engineer use?

A. `@dp.expect`
B. `@dp.expect_or_drop`
C. `@dp.expect_or_fail`
D. `@dp.expect_all`

---

### Question 22

A data engineer wants to add a `CHECK` constraint that calls a Python UDF to validate a column.

What happens?

A. It works, provided the UDF is registered in Unity Catalog
B. It fails — `CHECK` constraints cannot use user-defined functions
C. It works but is not enforced
D. It works only on managed tables

---

### Question 23

Which Spark configuration property applies to the **RDD API** rather than DataFrame and SQL shuffles?

A. `spark.sql.shuffle.partitions`
B. `spark.default.parallelism`
C. `spark.sql.autoBroadcastJoinThreshold`
D. `spark.sql.adaptive.coalescePartitions.enabled`

---

### Question 24

A job is scheduled to run every 5 minutes but each run takes 8 minutes. The team has not changed any concurrency settings.

What happens to the overlapping runs?

A. They run in parallel automatically
B. With the default max concurrent runs of 1, overlapping runs are skipped (or queued, if queueing is enabled)
C. The job fails with a concurrency error
D. The previous run is cancelled and the new run starts

---

### Question 25

Which task type would a data engineer use to run a different, existing job as a step within the current job?

A. Notebook task
B. Pipeline task
C. Run Job task
D. If/else condition task

---

### Question 26

A data engineer needs branching logic that chooses between two downstream paths based on the value of a row count computed by an upstream task.

Which mechanism should they use?

A. A `Run if` condition set to "All done"
B. An If/else condition task evaluating a boolean expression using a task value
C. A For each task
D. A retry policy with exponential backoff

---

### Question 27

A data engineer uses `{{tasks.count_rows.values.row_count}}` in a task configuration but accidentally types `{{tasks.count_rows.value.row_count}}`.

What happens?

A. The job fails immediately with a syntax error
B. The reference is silently treated as a literal string and passed through as typed
C. The value defaults to null
D. Databricks auto-corrects the reference

---

### Question 28

Which run view in the Lakeflow Jobs UI is best for determining whether a specific task has been failing repeatedly over many past runs?

A. Graph view
B. Timeline view
C. Matrix view
D. Runs list

---

### Question 29

A data engineer wants a job to run whenever new files land in a Unity Catalog external location, but no more than once every 15 minutes.

Which setting should they configure?

A. Debouncing set to 900 seconds
B. Cooldown set to 900 seconds
C. `maxFilesPerTrigger` set to 900
D. A cron schedule every 15 minutes

---

### Question 30

How long does Databricks retain job run history?

A. 7 days
B. 30 days
C. 60 days
D. Indefinitely

---

### Question 31

Which statement about bundle deployment modes is correct?

A. `mode: development` allows overriding the cluster with `--cluster-id`; `mode: production` does not
B. Both modes allow cluster override at deployment
C. `mode: production` allows cluster override; `mode: development` does not
D. Cluster override is configured per-resource and is unrelated to mode

---

### Question 32

A team needs to bring an existing, manually-created Lakeflow Job under bundle management **without recreating it or losing its run history**.

Which commands should they use?

A. `databricks bundle init` then `databricks bundle deploy`
B. `databricks bundle generate job` then `databricks bundle deployment bind`
C. `databricks bundle destroy` then `databricks bundle deploy`
D. `databricks bundle sync` then `databricks bundle run`

---

### Question 33

In production mode, a bundle deployment fails because the current Git branch does not match the configured branch.

Which flag overrides this validation?

A. `--auto-approve`
B. `--force`
C. `--force-lock`
D. `--select`

---

### Question 34

A data engineer configures Git credentials in Databricks for a private GitHub repository but can only read, not push.

What is the most likely cause?

A. The Git folder is in read-only mode
B. The Git credential was configured without Write permissions
C. GitHub is not a supported provider
D. Pull requests must be created before pushing

---

### Question 35 **[OFFICIAL]**

A data engineering team supports multiple business analysts who run ad hoc SQL queries throughout the day on curated Delta tables. The team needs to ensure efficient query performance, fast cluster startup, and support for multiple simultaneous users, while managing cost by avoiding unnecessary scaling to very large clusters.

Which cluster configuration meets these requirements?

A. A job cluster with autoscaling designed for scheduled ETL workflows
B. An all-purpose cluster configured with a fixed number of worker nodes
C. A high-concurrency cluster with autoscaling enabled
D. A single-node cluster configured for lightweight development tasks

---

### Question 36

Which two conditions must **both** be true for Adaptive Query Execution to treat a partition as skewed, using default settings?

A. Larger than 64 MB and more than 3× the median
B. Larger than 256 MB and more than 5× the median
C. Larger than 128 MB and more than 10× the median
D. Larger than 1 GB and more than 2× the median

---

### Question 37

Which operations does predictive optimization run automatically?

A. `OPTIMIZE`, `VACUUM`, and `ANALYZE`
B. `OPTIMIZE`, `ZORDER`, and `VACUUM`
C. `VACUUM`, `ANALYZE`, and `REFRESH`
D. `OPTIMIZE`, `CLUSTER BY`, and `MERGE`

---

### Question 38

A team enables predictive optimization but notices their external tables are not being maintained.

Why?

A. External tables require a separate maintenance schedule setting
B. Predictive optimization applies only to Unity Catalog managed tables
C. Predictive optimization requires DBR 17.3 LTS or above for external tables
D. External tables must be converted to Iceberg format first

---

### Question 39

Every cluster in a workspace suddenly fails to start with an init script error.

What should the data engineer investigate first?

A. Each cluster's individual cluster-scoped init scripts
B. A global init script configured by an admin, which runs on all clusters
C. The Databricks Runtime version
D. Cloud provider instance quotas

---

### Question 40

A data engineer converts an external Delta table to a managed table using `ALTER TABLE ... SET MANAGED`.

How long is the original data retained in the external location to allow rollback?

A. 7 days
B. 14 days
C. 30 days
D. It is deleted immediately

---

### Question 41

Which statement about `DENY` in Databricks is correct?

A. `DENY` is the standard way to remove access in Unity Catalog
B. `DENY` applies exclusively to the `hive_metastore` catalog and its objects, and is not supported by Unity Catalog
C. `DENY` can be undone by issuing a matching `GRANT`
D. `DENY` applies only to individual tables, never to schemas or catalogs

---

### Question 42

How is a service principal referenced in a `GRANT` statement?

A. By its display name
B. By its email address
C. By its `applicationId` value
D. By its workspace ID

---

### Question 43

A data engineer needs users to be able to **discover** that certain tables exist and view their metadata, without granting them the ability to read the data or the `USE CATALOG` privilege.

Which privilege accomplishes this?

A. `SELECT`
B. `BROWSE`
C. `USE SCHEMA`
D. `READ FILES`

---

### Question 44

A row filter UDF takes an `INT` parameter, but the table column passed to it is a `STRING`. ANSI mode is disabled. Values like `'exec'` cannot be cast.

What is the risk?

A. The query fails loudly with a cast error
B. Uncastable values silently convert to `NULL`, causing the filter to return incorrect result sets
C. The row filter is ignored entirely and all rows are returned
D. The table becomes read-only

---

### Question 45

Which statement about Unity Catalog privilege inheritance is correct?

A. Privileges inherit upward, so a table grant confers schema access
B. Granting `SELECT` on a schema applies to all current and future tables in that schema
C. Privileges must be granted individually on every object; there is no inheritance
D. Inheritance applies only to catalogs, not schemas

---

**End of Exam 2.** Check your answers in [`exam-2-answers.md`](exam-2-answers.md).

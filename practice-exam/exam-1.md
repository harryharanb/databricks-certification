# Practice Exam 1

**45 questions · 90 minutes · no notes**

Record your answers before checking [`exam-1-answers.md`](exam-1-answers.md).

---

### Question 1

A data engineering team is designing a workspace deployment. They need to understand where their data is actually processed when using classic compute.

Where does the classic compute plane run?

A. In the Databricks account, in the same region as the workspace
B. In the customer's own AWS account, inside the workspace's virtual network
C. In the Databricks control plane alongside the web application
D. In a shared multi-tenant compute layer managed by Databricks

---

### Question 2

A data engineer needs to run an ad hoc analysis using R on a large dataset, and also requires direct access to Spark's RDD APIs for a legacy transformation.

Which compute configuration meets these requirements?

A. Serverless compute with Unity Catalog enabled
B. Classic compute with Standard access mode
C. Classic compute with Dedicated access mode
D. A serverless SQL warehouse

---

### Question 3

A team is concerned about concurrent writes to a Delta table causing deadlocks between their ingestion job and their compaction job.

Which statement correctly describes Delta Lake's concurrency behavior?

A. Delta Lake uses pessimistic locking, so writers queue and deadlocks are possible under heavy load
B. Delta Lake uses optimistic concurrency control without locks, so deadlocks cannot occur
C. Delta Lake serializes all writes through the driver, preventing any concurrency
D. Delta Lake requires an explicit `LOCK TABLE` statement before concurrent writes

---

### Question 4

A data engineer is configuring Auto Loader to ingest JSON files. New fields are being added to the source system periodically, and the team must ensure the pipeline picks them up without losing data.

Using the default `schemaEvolutionMode`, what happens when a new column appears?

A. The new column is silently ignored and the stream continues
B. The new column is added to the schema and the stream continues without interruption
C. The new column is added to the schema location, the stream fails with `UnknownFieldException`, and a restart resumes with the evolved schema
D. The stream fails permanently and requires manual schema definition before it can run again

---

### Question 5

A data engineer is ingesting semi-structured JSON where some records contain unexpected fields and occasional type mismatches. The team must not lose any of these records.

Which Auto Loader feature captures the unmatched data?

A. The `_metadata` column
B. The `_rescued_data` column
C. The `cloudFiles.schemaHints` option
D. The `MSCK REPAIR TABLE` command

---

### Question 6

A pipeline ingests millions of small files per hour from an S3 bucket. The team has noticed a sharp increase in cloud storage `LIST` API costs.

Which change should the data engineer make?

A. Switch Auto Loader from file notification mode to directory listing mode
B. Switch Auto Loader from directory listing mode to file notification mode
C. Increase `cloudFiles.maxFilesPerTrigger` to reduce the number of triggers
D. Replace Auto Loader with `COPY INTO` on a nightly schedule

---

### Question 7

A data engineer schedules a `COPY INTO` command to run every hour against the same cloud storage path.

What is the default behavior for files that were loaded in a previous run?

A. They are reloaded, producing duplicate rows
B. They are skipped, because `COPY INTO` provides exactly-once file processing by default
C. The command fails with a duplicate file error
D. They are reloaded only if their modification timestamp has changed

---

### Question 8

A team is setting up a Lakeflow Connect managed connector to ingest change data from a PostgreSQL database.

Which statement about the ingestion pipeline architecture is correct?

A. Both the ingestion gateway and the ingestion pipeline run on serverless compute
B. The ingestion gateway runs on classic compute and the ingestion pipeline runs on serverless compute
C. Both components run on classic compute in the customer's VPC
D. The ingestion gateway runs on serverless compute and the ingestion pipeline runs on classic compute

---

### Question 9

A SQL-only team needs a scalable, robust way to incrementally ingest files from cloud object storage into Unity Catalog tables, with automatic schema evolution.

What does Databricks currently recommend?

A. `COPY INTO` scheduled with a Lakeflow Job
B. A streaming table defined with `CREATE OR REFRESH STREAMING TABLE ... FROM STREAM read_files(...)`
C. A notebook using the PySpark `cloudFiles` reader
D. A JDBC connection with `partitionColumn` configured

---

### Question 10

A data engineer configures an Auto Loader stream on serverless compute using `Trigger.ProcessingTime("5 minutes")`. The stream fails to start.

What is the most likely cause?

A. Serverless compute does not support Structured Streaming at all
B. `Trigger.ProcessingTime` is not supported on serverless compute
C. Auto Loader requires classic compute regardless of trigger type
D. The trigger interval must be at least 10 minutes on serverless

---

### Question 11

A company needs to ingest data from Salesforce into Unity Catalog–governed tables with minimal engineering effort, including authentication, incremental reads, and schema evolution handled automatically.

Which approach should the data engineer choose?

A. A notebook using the Salesforce REST API, scheduled with a Lakeflow Job
B. A Lakeflow Connect managed SaaS connector
C. Auto Loader pointed at an S3 export of Salesforce data
D. A JDBC connection with query pushdown

---

### Question 12

A data engineer wants a file arrival trigger to run a job once per burst of files, rather than once per individual file, when files land in clusters throughout the day.

Which setting achieves this?

A. Cooldown
B. Debouncing
C. `maxFilesPerTrigger`
D. Minimum time between triggers

---

### Question 13

A data engineer writes the following PySpark code to combine two DataFrames and expects duplicates to be removed:

```python
df_combined = df_a.union(df_b)
```

What is the actual behavior?

A. Duplicates are removed, matching SQL's `UNION`
B. Duplicates are kept, matching SQL's `UNION ALL`
C. An error is raised if the schemas differ in column order
D. Only rows present in both DataFrames are returned

---

### Question 14

A silver table contains an array column `items`. Some records have a `NULL` value in that column. A data engineer flattens the array:

```python
df.withColumn("item", explode(col("items")))
```

After the transformation, rows with `NULL` arrays have disappeared from the output.

What should the data engineer use instead?

A. `posexplode()`
B. `explode_outer()`
C. `flatten()`
D. `array_union()`

---

### Question 15

A data engineer needs to keep only one row per `order_id` in a silver table, retaining the record with the most recent `updated_at` timestamp.

Which approach guarantees the correct row is kept?

A. `df.distinct()`
B. `df.dropDuplicates(["order_id"])`
C. `row_number()` over a window partitioned by `order_id` ordered by `updated_at` descending, filtered to `rn = 1`
D. `df.dropDuplicates(["order_id", "updated_at"])`

---

### Question 16

An analytics team needs an approximate count of distinct user IDs across a very large table. Exact precision is not required, and query speed matters.

Which function should the data engineer use?

A. `count("user_id")`
B. `countDistinct("user_id")`
C. `approx_count_distinct("user_id")`
D. `collect_set("user_id")`

---

### Question 17

A data engineer wants summary statistics including the 25th, 50th, and 75th percentiles for a DataFrame's numeric columns.

Which method returns these by default?

A. `df.describe()`
B. `df.summary()`
C. `df.count()`
D. `df.explain()`

---

### Question 18

A BI team runs the same expensive aggregation query on a dashboard dozens of times per hour. The underlying data updates hourly. Query latency must be minimal.

Which Unity Catalog object should the data engineer build?

A. A standard view
B. A materialized view
C. A streaming table
D. A temporary view

---

### Question 19

A team creates a materialized view in Databricks SQL and asks how the refresh is billed.

Which statement is correct?

A. Refreshes consume the SQL warehouse's compute and are billed as warehouse DBUs
B. Refreshes run on an automatically created serverless pipeline, billed as serverless Lakeflow pipelines DBUs, independent of the SQL warehouse
C. Refreshes run on the all-purpose cluster attached to the notebook that created them
D. Refreshes are free; only the initial creation is billed

---

### Question 20

A data engineer adds a data quality expectation to a Lakeflow pipeline using `@dp.expect("valid_amount", "amount >= 0")`. After the pipeline runs, records with negative amounts are found in the target table.

Why?

A. The expectation syntax is incorrect
B. `@dp.expect` warns and tracks metrics but still writes invalid records to the target
C. Expectations only apply to streaming tables, not materialized views
D. The expectation was evaluated before the transformation ran

---

### Question 21

A data engineer needs to guarantee that no rows with a negative `amount` can ever be written to a Delta table.

Which mechanism enforces this?

A. A `PRIMARY KEY` constraint on `amount`
B. A `CHECK` constraint on `amount`
C. A `UNIQUE` constraint on `amount`
D. A `FOREIGN KEY` constraint referencing a valid-amounts table

---

### Question 22

A join between a very large fact table and a small dimension table is causing an expensive shuffle of the fact table.

Which optimization eliminates the shuffle of the large side?

A. Increasing `spark.sql.shuffle.partitions`
B. A broadcast join
C. A cross join
D. Setting `spark.sql.autoBroadcastJoinThreshold` to `-1`

---

### Question 23

A data engineer wants to confirm which Spark configuration property controls the number of partitions produced by a shuffle in DataFrame and SQL operations.

Which property is it?

A. `spark.default.parallelism`
B. `spark.sql.shuffle.partitions`
C. `spark.executor.memory`
D. `spark.sql.files.maxPartitionBytes`

---

### Question 24

A job has three tasks. `cleanup_task` must run after `main_task` regardless of whether `main_task` succeeded, failed, or was skipped.

Which `Run if` condition should be configured on `cleanup_task`?

A. All succeeded
B. At least one failed
C. All done
D. None failed

---

### Question 25

A data engineer configures an `alert_task` with the `Run if` condition **At least one failed**. The upstream task succeeds.

What status does `alert_task` receive?

A. Failed
B. Upstream failed
C. Excluded
D. Timed Out

---

### Question 26

A `For each` task iterates over a list of 12 regions, running a nested notebook task for each. The data engineer expects them to run in parallel but observes them running one at a time.

Why?

A. `For each` tasks are always sequential and cannot be parallelized
B. The default concurrency for a `For each` task is 1
C. The nested task type does not support concurrency
D. Job-level max concurrent runs is limiting the iterations

---

### Question 27

A downstream aggregation job must run only after all five of its upstream source tables have been refreshed. The refresh timing of those tables varies and is controlled by other teams.

Which trigger configuration meets this requirement?

A. A scheduled cron trigger set to run after the latest expected refresh time
B. A table update trigger monitoring all five tables with the "all tables" condition
C. A file arrival trigger on the tables' storage locations
D. A continuous trigger

---

### Question 28

A data engineer configures a file arrival trigger on a Unity Catalog volume. The upstream process writes a file with the same name each hour, overwriting the previous version. The job never triggers.

Why?

A. File arrival triggers require an external location, not a volume
B. File arrival triggers only fire on new files; overwriting an existing file does not trigger a run
C. The cooldown period is preventing the trigger from firing
D. File arrival triggers do not scan subdirectories

---

### Question 29

A job with eight tasks fails at task five. The data engineer fixes the underlying data issue and wants to resume without re-running the four successful tasks.

What should they use?

A. Run now
B. A repair run
C. Increase the retry count and wait
D. Clone the job and remove the completed tasks

---

### Question 30

A job run reports a status of **Succeeded with failures**.

What does this indicate?

A. The job succeeded but produced data quality warnings
B. Some tasks failed, but the job's leaf tasks succeeded
C. The job succeeded on retry after an initial failure
D. The job succeeded but exceeded its duration threshold

---

### Question 31

A team deploys a bundle to their development target. They notice that none of the deployed jobs are running on their configured schedules.

Why?

A. The bundle failed to deploy the schedule configuration
B. In `mode: development`, all job schedules and triggers are paused automatically
C. Schedules require a service principal, which is not configured
D. Development targets do not support scheduled jobs

---

### Question 32

A data engineer sets a bundle variable's value in three places: a `default` in the variable definition, a per-target `variables` block, and a `--var` flag on the CLI command.

Which value is used?

A. The `default` value
B. The per-target value
C. The `--var` CLI flag value
D. The deployment fails due to conflicting definitions

---

### Question 33

A CI pipeline must deploy a bundle to production without any interactive prompts.

Which command is correct?

A. `databricks bundle deploy --target prod`
B. `databricks bundle deploy --target prod --auto-approve`
C. `databricks bundle run --target prod`
D. `databricks bundle sync --target prod --watch`

---

### Question 34 **[OFFICIAL]**

A team wants a modular way to deploy, version, and orchestrate ETL pipelines in Databricks—enabling CI/CD and repeatability.

Which feature supports this requirement?

A. Use models in Unity Catalog to represent ETL jobs, where each model stores the pipeline code artifact and CI/CD promotes versions by updating model aliases tied to Job tasks.
B. Package transformation logic as wheel libraries stored in Unity Catalog Volumes and bind them to Jobs tasks to ensure deterministic deployment across environments.
C. Package API logic inside a Volume-mounted notebook, and use Jobs API v2 to trigger the notebook, depending on notebook revision history to act as a versioning system.
D. Use DABs to define resources and code assets, version them in Git, and promote deployments across environments through automated CI/CD actions.

---

### Question 35

Three data engineers share a single Databricks Git folder. They keep finding that files change unexpectedly and branch state is inconsistent.

What does Databricks recommend?

A. Enable sparse checkout on the shared folder
B. Each developer should have their own Git folder and work in separate branches
C. Use the web terminal for all Git operations instead of the UI
D. Configure a service principal to own the shared folder

---

### Question 36 **[OFFICIAL]**

A data engineer notices a batch job's duration has doubled after a new data source was onboarded. In the Spark UI, the longest stage shows that most tasks finish in under 30 seconds, but one task takes over 10 minutes. The stage's task summary shows Min/Median shuffle read near 400 MB while Max shuffle read exceeds 5 GB.

Which solution reduces the job runtime?

A. Increase cluster size to add more executors so the slow task finishes faster
B. Confirm adaptive query execution with skew join handling is active to automatically split the oversized partition at runtime
C. Reduce `spark.sql.shuffle.partitions` to coalesce more work into fewer tasks
D. Manually repartition the dataset using a salt key before the join to distribute skewed keys evenly

---

### Question 37

A data engineer reviews the Spark UI and finds significant non-zero values in the **Spill (Disk)** column for a shuffle stage.

Which change is most likely to help?

A. Decrease `spark.sql.shuffle.partitions` to create fewer, larger partitions
B. Increase `spark.sql.shuffle.partitions` to create more, smaller partitions
C. Disable adaptive query execution
D. Increase `spark.sql.autoBroadcastJoinThreshold`

---

### Question 38

A team maintains a large, fast-growing table that is frequently filtered on a high-cardinality column. Their current partitioning scheme produces too many small files, and they anticipate query patterns will change over time.

What should the data engineer implement?

A. Z-ORDER on the high-cardinality column
B. Liquid clustering with `CLUSTER BY`
C. Repartition the table by a lower-cardinality column
D. Increase the partition granularity

---

### Question 39

A data engineer runs `df.collect()` on a large result set and the notebook session crashes.

What is the appropriate fix?

A. Add more worker nodes to the cluster
B. Increase `spark.sql.shuffle.partitions`
C. Upgrade the driver node to a larger instance type
D. Enable adaptive query execution

---

### Question 40

A data engineer runs `DROP TABLE` on an external table in Unity Catalog.

What happens to the underlying data files in cloud storage?

A. They are deleted immediately
B. They are deleted after a 7-day recovery period
C. They remain in cloud storage and must be deleted manually
D. They are moved to a Unity Catalog trash location

---

### Question 41

An analyst is granted `SELECT` on the table `main.sales.orders` but still receives a permission error when querying it.

What is the most likely cause?

A. The analyst also needs `MODIFY` on the table
B. The analyst is missing `USE CATALOG` on `main` and `USE SCHEMA` on `main.sales`
C. The table has a row filter that excludes the analyst
D. `SELECT` must be granted at the metastore level

---

### Question 42

A workspace admin grants a group `ALL PRIVILEGES` on a catalog. Members of the group report that they cannot transfer ownership of objects or manage other users' privileges.

Why?

A. `ALL PRIVILEGES` does not include `MANAGE`
B. Ownership transfer requires account admin status
C. `ALL PRIVILEGES` only applies to schemas, not catalogs
D. The grant needs to be repeated at the schema level

---

### Question 43

A data engineer must ensure that users in the `hr` group see full Social Security numbers while all other users see only the last four digits, on a single Delta table.

Which mechanism should they use?

A. A row filter applied with `ALTER TABLE ... SET ROW FILTER`
B. A column mask applied with `ALTER TABLE ... ALTER COLUMN ... SET MASK`
C. A `CHECK` constraint on the SSN column
D. Revoking `SELECT` from all non-HR users

---

### Question 44

A data engineer writes a dynamic view using `is_member('analysts')` to control access. A reviewer flags this as outdated.

Which function should be used instead?

A. `current_user()`
B. `session_user()`
C. `is_account_group_member('analysts')`
D. `has_privilege('analysts')`

---

### Question 45

An organization has sensitive columns spread across hundreds of tables in several catalogs. New tables containing sensitive data are created weekly. Masking must be applied consistently and managed centrally by governance admins rather than individual table owners.

What should they implement?

A. A column mask UDF applied to each table with `ALTER TABLE`
B. Unity Catalog ABAC policies driven by governed tags
C. A dynamic view over each table
D. Revoke `SELECT` and grant access only through curated views

---

**End of Exam 1.** Check your answers in [`exam-1-answers.md`](exam-1-answers.md).

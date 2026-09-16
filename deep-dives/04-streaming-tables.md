# Streaming tables — refresh, flows, backfill and reset

> ### 📎 Partly exam material, like deep dive 3
>
> **Streaming tables themselves are Associate scope.** Domain 2 Objective covers
> `CREATE OR REFRESH STREAMING TABLE`, `STREAM read_files(...)`, `SCHEDULE EVERY`
> and the full-refresh trap — and
> [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md)
> is **complete for the exam without this page**.
>
> Beyond it: **why discovery mode is not a trigger** (§2) · **`CREATE FLOW` and
> `AUTO CDC`** (§5–7) · **`ONCE` backfill flows** (§8) · **what ad-hoc DML really
> does** (§9) · **reset semantics** (§10).
>
> §5–7 and §9 are **Professional** territory —
> [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md).
> §2, §3, §8 and §10 are operational knowledge neither exam tests directly and every
> real pipeline needs.

**Extends:** [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md) · [`../de-associate/02-ingestion/04-file-detection-modes.md`](../de-associate/02-ingestion/04-file-detection-modes.md) · [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md) · [`../de-professional/10-data-modeling/03-dimensional-modeling.md`](../de-professional/10-data-modeling/03-dimensional-modeling.md) · related: [`03-read-write-apis-and-merge-targets.md`](03-read-write-apis-and-merge-targets.md) (the DataFrame-API half), [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md), [`../lakehouse/src/ingestion/`](../lakehouse/src/ingestion/) (working code)

> **This page is the home for all streaming-table deep-dive material.** §5–7 were
> split out of [deep dive 3](03-read-write-apis-and-merge-targets.md), which now
> stops at the DataFrame API (`foreachBatch` + `MERGE`) and hands the declarative
> SQL side over here.

---

The question this answers: *a streaming table gets created once — then what? What starts it running, what can I write into it by hand, how do I load history from a different location, and how do I throw it all away and begin again?*

The short version: **a streaming table is a target, flows supply it, and nothing happens until something starts an update.**

---

## 1. The mental model: a target, supplied by flows ⭐

Everything on this page follows from one idea. A streaming table is **not a kind of query** — it's a **destination**, and one or more **flows** write into it:

```
   read_files('s3://…/raw/')   ──▶ ┌──────────────────┐
                                   │  append flow     │──┐
   STREAM(bronze.eu_events)    ──▶ │  append flow     │──┤
                                   │                  │  ├──▶  STREAMING TABLE
   read_files('s3://…/archive/')──▶│  ONCE flow       │──┤        (the target)
                                   │                  │  │
   STREAM(customer_changes)    ──▶ │  AUTO CDC flow   │──┘
                                   └──────────────────┘
        sources                      flows                    target
```

⭐ **`CREATE STREAMING TABLE x AS SELECT … FROM STREAM(src)` is sugar for "one append flow."** That is why the CTAS form is append-only — the *flow type* is append-only, not the table. Swap the flow and the same table takes merges.

### The three shapes

| Syntax | Semantics | Keys? |
|---|---|---|
| `CREATE STREAMING TABLE x AS SELECT … FROM STREAM(src)` | **append only** | ✗ |
| `CREATE OR REFRESH STREAMING TABLE x;` + `CREATE FLOW … AUTO CDC INTO x` | **merge / upsert** | ✅ `KEYS` |
| `CREATE MATERIALIZED VIEW x AS SELECT …` | full recompute | ✗ (no key concept) — see [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md) |

⚠️ **You cannot change ST → MV (or back) in place.** A full refresh does not help. Drop the table first, or rename the new dataset.

---

## 2. Discovery mode is not a trigger ⚠️⭐

The most common misreading of Auto Loader. **File-discovery mode and refresh cadence are completely decoupled.**

Directory listing vs. file notification decides only *how an update finds new files once an update is already running*. **Neither one wakes the table up.** Something has to start the update first:

```
                 ┌─ SCHEDULE clause            (the usual answer)
 update starts ──┼─ REFRESH STREAMING TABLE    (manual, or from a job)
                 └─ continuous pipeline mode   (the stream never stops)
                          │
                          ▼
              ── only now does discovery mode matter ──
              directory listing → LIST the path, diff against the checkpoint
              file events       → drain the SNS/SQS queue
```

With **directory listing**, every update issues a full `LIST` against the path, compares it to the checkpoint of already-seen files, processes what's new, and exits.

⭐ **The cost is therefore *per update*** — which is exactly why "refresh more often" and "directory listing" pull against each other, and why the docs recommend file events for continuous triggers:

> "directory listing mode **continuously lists the entire directory** and can significantly increase `LIST` API costs."

⚠️ **Auto Loader tracks *files seen*, not a timestamp watermark.** A file dropped into the watched path is picked up on the next update regardless of its modification time. That is what makes §8's backfill-by-copying option work — and what makes it messy.

⚠️ **File notification falls back to directory listing** if the stream runs too infrequently and its cache expires. With file events, run at least every 7 days. See [`../de-associate/02-ingestion/04-file-detection-modes.md`](../de-associate/02-ingestion/04-file-detection-modes.md).

---

## 3. Scheduling the refresh ⭐

```sql
CREATE OR REFRESH STREAMING TABLE bronze_events
SCHEDULE EVERY 1 HOUR
AS SELECT * FROM STREAM read_files('s3://bucket/raw/events', format => 'json');
```

Two documented forms:

| Form | Syntax | Documented range |
|---|---|---|
| Interval | `SCHEDULE [REFRESH] EVERY n { HOUR \| DAY \| WEEK }[S]` | **1–72 hours · 1–31 days · 1–8 weeks** |
| Cron | `SCHEDULE CRON '<quartz>' [AT TIME ZONE '<tz>']` | finer than hourly |

⭐ **`EVERY` bottoms out at one hour.** There is no `EVERY 5 MINUTES`. Sub-hourly needs cron:

```sql
SCHEDULE CRON '0 0/15 * * * ?' AT TIME ZONE 'UTC'   -- every 15 minutes
```

### Changing it later, without redefining the table

```sql
ALTER STREAMING TABLE bronze_events ADD SCHEDULE CRON '0 0/15 * * * ?' AT TIME ZONE 'UTC';
ALTER STREAMING TABLE bronze_events ALTER SCHEDULE EVERY 6 HOURS;
ALTER STREAMING TABLE bronze_events DROP SCHEDULE;

REFRESH STREAMING TABLE bronze_events;   -- manual; works with or without a schedule
```

`ALTER STREAMING TABLE` also carries `ALTER COLUMN`, `SET`/`DROP ROW FILTER`, `SET`/`UNSET TAGS` and `SET OWNER TO`. ⚠️ Plain `ALTER TABLE` is **not** supported against a streaming table — redefine with `CREATE OR REFRESH`.

### Scheduled is not the same as streaming ⭐

A scheduled streaming table is effectively **`Trigger.AvailableNow` on a timer**: spin up, drain whatever is there, shut down. That is the right shape for most ingestion, and it's why STs run on a serverless pipeline rather than a warehouse.

**For genuine low latency, don't schedule at all** — put the table in a Lakeflow pipeline in **continuous** mode, where the stream stays up and the trigger becomes its own processing time.

⚠️ **Not doc-confirmed:** what a standalone ST does with **no** `SCHEDULE`. The syntax reference only says "the schedule can be provided as part of the `CREATE` command." Observed behaviour is an initial update at creation and then nothing until `REFRESH` — verify in your own workspace rather than taking it from this page.

---

## 4. `AS SELECT … FROM STREAM(…)` is append-only

`STREAM()` marks the source as an incremental read; the CTAS form creates the implicit append flow. No key, no matching, no update path:

```sql
CREATE OR REFRESH STREAMING TABLE bronze_orders
AS SELECT * FROM STREAM read_files('/Volumes/c/s/v/raw/', format => 'json');
```

⭐ **The `STREAM` keyword is mandatory.** Without it, `read_files` is a batch read and the definition fails with *"Cannot create streaming table from batch query."*

⚠️ **Two spellings, don't mix them:** `STREAM read_files(...)` for function sources (no extra parens) · `STREAM(table_name)` for table sources.

---

## 5. `AUTO CDC INTO` supplies the merge ⭐

Not reachable through the CTAS form. Declare the target **with no query body**, then attach a flow:

```sql
-- 1. target streaming table — note: NO query body
CREATE OR REFRESH STREAMING TABLE dim_customer;

-- 2. a separate flow supplies merge semantics
CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes)
KEYS (customer_id)              -- the business key
APPLY AS DELETE WHEN operation = 'DELETE'
SEQUENCE BY updated_at          -- resolves out-of-order events
STORED AS SCD TYPE 1;           -- TYPE 2 adds __START_AT / __END_AT
```

This is the declarative equivalent of [deep dive 3 §7](03-read-write-apis-and-merge-targets.md)'s `foreachBatch` + `MERGE`, and `SEQUENCE BY` handles the within-batch dedupe you would otherwise hand-write.

⚠️ **Clause order is fixed by the grammar, not stylistic**: `KEYS` → `[APPLY AS DELETE WHEN]`/`[APPLY AS TRUNCATE WHEN]` → `SEQUENCE BY` → `[COLUMNS]` → `[STORED AS]` → `[TRACK HISTORY ON]`, per the SQL syntax reference (`ldp-sql-ref-apply-changes-into`). `APPLY AS DELETE WHEN` must precede `SEQUENCE BY` — reversed order is a parse error.

### Two constraints worth memorising ⚠️

⭐ **A streaming table cannot have both an `AS SELECT` body and an `AUTO CDC` flow.** One or the other. Converting an existing append table means redeclaring it empty and attaching a flow.

⭐ **`AUTO CDC` is Lakeflow-pipeline-only.** Per the docs: *"The `AUTO CDC` APIs are not supported by Apache Spark Declarative Pipelines."* Not available as ad-hoc SQL in a warehouse or notebook, and not in open-source SDP.

⚠️ **You cannot stream directly from an `AUTO CDC` target** — downstream consumers read its **change data feed** instead. A naive *CDC into silver → stream silver into gold* medallion design does not work.

### Initial backfill: how a fresh Type 2 target builds history ⭐

A common question when pointing `AUTO CDC` at a source that already holds years of history: does the target start from the latest row per key and move forward, or rebuild the whole history?

⭐ **It rebuilds the whole history, ordered by `SEQUENCE BY` — not by arrival order.** For every key, `AUTO CDC` collects all events for that key, sorts them by the sequencing column, and reconstructs the full `__START_AT`/`__END_AT` chain from that order. This is the same out-of-order guarantee [de-professional §1.4](../de-professional/01-python-and-testing/04-auto-cdc.md#-why-sequence-by-matters) describes for ongoing CDC — it applies identically to a cold start against years of backlog. The target ends up looking exactly as if the events had arrived in chronological order, regardless of how they actually landed.

**How the backlog is actually consumed:** `FROM STREAM(source)` is a Structured Streaming read. With no prior checkpoint, the first pipeline update drains the entire backlog — but as a **series of micro-batches**, not one atomic bulk write and not chunked by calendar day. Batch boundaries come from the source's own rate-limiting:

| Source | What governs micro-batch size |
|---|---|
| Delta table | `maxFilesPerTrigger` / `maxBytesPerTrigger` |
| Auto Loader (cloud files) | `maxFilesPerTrigger` / `maxBytesPerTrigger` |
| Kafka / Kinesis / etc. | offset range per trigger |

A triggered (batch) pipeline update keeps running micro-batches back-to-back until the backlog is drained, so it behaves close to "bulk" from the outside — but correctness never depends on the batch boundaries. `AUTO CDC` maintains per-key state across micro-batches, so a key whose events land split across several micro-batches still gets stitched into the correct chronological `__START_AT`/`__END_AT` sequence.

⚠️ **Not doc-confirmed:** the exact default micro-batch sizing/chunking algorithm for a cold-start backfill on a plain Delta source versus Auto Loader isn't published with concrete numbers. If you need predictable, bounded backfill behaviour (e.g. avoiding one very large first micro-batch on years of history), set `maxBytesPerTrigger` / `maxFilesPerTrigger` explicitly on the source read rather than relying on defaults.

---

## 6. Transformations go in a view, and soft deletes ⭐

### `stream()` takes a relation, not a subquery

The documented pattern is an intermediate view that does the derivation:

```sql
-- transformation lives here
CREATE OR REFRESH TEMPORARY STREAMING VIEW customer_changes_enriched AS
SELECT
  customer_id,
  name,
  email,
  updated_at,
  operation,
  CASE WHEN operation = 'DELETE' THEN 'Y' ELSE 'N' END AS dlt_ind,
  current_timestamp() AS ingested_at
FROM STREAM(bronze.customer_changes);

CREATE OR REFRESH STREAMING TABLE dim_customer;

CREATE FLOW customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes_enriched)
KEYS (customer_id)
SEQUENCE BY updated_at
COLUMNS * EXCEPT (operation)      -- keep dlt_ind, drop the raw op code
STORED AS SCD TYPE 1;
-- note: NO "APPLY AS DELETE WHEN" ← this is what makes it a soft delete
```

⭐ **`COLUMNS * EXCEPT (…)`** is how you shape the target so it isn't a mirror of the source.

### Soft delete = omitting `APPLY AS DELETE WHEN` ⭐

`APPLY AS DELETE WHEN` is **optional**. Omit it and a `DELETE` event becomes an ordinary upsert — so a derived `dlt_ind = 'Y'` updates the row in place.

| Config | A delete event does |
|---|---|
| `APPLY AS DELETE WHEN operation = 'DELETE'` | **hard delete** — row removed |
| *(clause omitted)* + derived flag | **soft delete** — row updated, `dlt_ind = 'Y'` |

### ⚠️ The trap this walks into

**Many CDC formats send `NULL` for non-key columns on a delete event** — Debezium's `after` image is null for deletes, and several other feeds behave the same way.

Under SCD Type 1 an upsert writes *all* projected columns, so a null delete payload gives you:

```
customer_id = 42, name = NULL, email = NULL, dlt_ind = 'Y'   ← row kept, data destroyed
```

With `APPLY AS DELETE WHEN` this never surfaces — the row is removed rather than overwritten — which is why the problem stays hidden until production.

**The fix belongs in the view**, where the transformation already is:

```sql
CREATE OR REFRESH TEMPORARY STREAMING VIEW customer_changes_enriched AS
SELECT
  customer_id,
  COALESCE(after_name,  before_name)  AS name,   -- fall back to the BEFORE image
  COALESCE(after_email, before_email) AS email,
  updated_at,
  CASE WHEN operation = 'DELETE' THEN 'Y' ELSE 'N' END AS dlt_ind
FROM STREAM(bronze.customer_changes);
```

⚠️ **Check what your feed actually emits before relying on this.** If it carries no before-image, soft delete via `AUTO CDC` isn't viable — fall back to `foreachBatch` + `MERGE` with an explicit `whenMatchedUpdate(set = {"dlt_ind": "'Y'"})` that touches only the flag.

⚠️ **Soft-deleted rows remain present**, so every downstream reader must remember `WHERE dlt_ind = 'N'`. That is the real cost of soft delete — worth a filtered view over the target so the filter isn't optional.

---

## 7. Fan-in: multiple append flows into one target

Append flows aren't limited to one per table. This is the documented way to union sources — **not** a `UNION` in the query:

```sql
CREATE OR REFRESH STREAMING TABLE events;

CREATE FLOW eu_events AS INSERT INTO events BY NAME
  SELECT * FROM STREAM(eu_source);

CREATE FLOW us_events AS INSERT INTO events BY NAME
  SELECT * FROM STREAM(us_source);
```

⭐ **Each flow keeps its own independent checkpoint.** That is the whole point: adding a source later doesn't disturb the progress of the existing ones, and one slow source can't block another.

`BY NAME` matches columns by name rather than position — use it, since flows are added at different times by different people.

### Worked example: star schema — dimension via `AUTO CDC`, fact via fan-in with dedup ⭐

Putting §5 and §7 together against a concrete star schema: [dimensional modeling](../de-professional/10-data-modeling/03-dimensional-modeling.md) maps **facts → streaming tables (fan-in), dimensions → `AUTO CDC`**. Here's both sides for a `dim_customer` / `fact_sales` pair, including the two problems that show up the moment there's more than one silver source: resolving the dimension key at load time, and deduplicating events that a source reprocesses.

**1. The dimension — one `AUTO CDC` flow, Type 2 for history:**

```sql
CREATE OR REFRESH STREAMING TABLE dim_customer;

CREATE FLOW dim_customer_cdc AS AUTO CDC INTO dim_customer
FROM STREAM(silver.customer_changes)
KEYS (customer_id)
APPLY AS DELETE WHEN operation = 'DELETE'
SEQUENCE BY updated_at
STORED AS SCD TYPE 2;
```

`KEYS` + `SEQUENCE BY` give it what a fan-in flow structurally cannot — a concept of "this row is the same logical entity as that row" and a correct ordering under reprocessing. That's why dimensions use `AUTO CDC` and facts don't: a duplicated or out-of-order CDC event just gets re-applied to the same key/version, which is idempotent by construction. An append flow has no such concept — every row it sees becomes a new row.

**2. The fact sources — dedup and dimension-key resolution live in the view, per source:**

```sql
CREATE OR REFRESH TEMPORARY STREAMING VIEW online_sales_enriched AS
SELECT order_id AS event_id, product_id, quantity, amount, order_time, channel, customer_key
FROM (
  SELECT
    o.order_id, o.sku AS product_id, o.qty AS quantity, o.price AS amount,
    o.order_time, 'online' AS channel, d.customer_key,
    ROW_NUMBER() OVER (PARTITION BY o.order_id ORDER BY o.order_time) AS rn
  FROM STREAM(silver.online_orders) o
  LEFT JOIN dim_customer d                          -- point-in-time dimension lookup
    ON o.customer_id = d.customer_id
   AND o.order_time >= d.__START_AT
   AND (o.order_time < d.__END_AT OR d.__END_AT IS NULL)
)
WHERE rn = 1;                                        -- drop duplicates from source reprocessing

CREATE OR REFRESH TEMPORARY STREAMING VIEW instore_sales_enriched AS
SELECT order_id AS event_id, product_id, quantity, amount, order_time, channel, customer_key
FROM (
  SELECT
    s.order_id, s.item_code AS product_id, s.qty AS quantity, s.unit_price AS amount,
    s.order_time, 'in_store' AS channel, d.customer_key,
    ROW_NUMBER() OVER (PARTITION BY s.order_id ORDER BY s.order_time) AS rn
  FROM STREAM(silver.instore_orders) s
  LEFT JOIN dim_customer d
    ON s.customer_id = d.customer_id
   AND s.order_time >= d.__START_AT
   AND (s.order_time < d.__END_AT OR d.__END_AT IS NULL)
)
WHERE rn = 1;
```

The `ROW_NUMBER() PARTITION BY order_id` inside each view is the dedup — it keeps exactly one row per logical event regardless of how many times the source stream replays it. This is a **stream-static join** (streaming fact rows against the current state of `dim_customer`), which is why the surrogate-key lookup and the dedup can both live in the same view: both are per-source, per-microbatch transformations, not stateful merges against the target.

**3. The fact table — fan-in, unchanged from §7:**

```sql
CREATE OR REFRESH STREAMING TABLE fact_sales;

CREATE FLOW online_sales AS INSERT INTO fact_sales BY NAME
SELECT * FROM STREAM(online_sales_enriched);

CREATE FLOW instore_sales AS INSERT INTO fact_sales BY NAME
SELECT * FROM STREAM(instore_sales_enriched);
```

### Two dedup shapes, and the state cost

| Shape | Query | State |
|---|---|---|
| `ROW_NUMBER` / `DISTINCT` (above) | keep first (or last) per key, no time bound | ⚠️ **Unbounded** — the engine must remember every key it has ever seen to catch a duplicate that arrives next month |
| Windowed `GROUP BY key, window(event_time, 'N')` | aggregate within a bounded window | **Bounded** — only catches duplicates that arrive within `N` of the original event |

```sql
-- Bounded-state alternative, if reprocessing is known to happen within a day
SELECT o.order_id, o.sku AS product_id, MIN(o.qty) AS quantity, MIN(o.price) AS amount,
       MIN(o.order_time) AS order_time, 'online' AS channel, MIN(d.customer_key) AS customer_key
FROM STREAM(silver.online_orders) o
LEFT JOIN dim_customer d
  ON o.customer_id = d.customer_id
 AND o.order_time >= d.__START_AT AND (o.order_time < d.__END_AT OR d.__END_AT IS NULL)
GROUP BY o.order_id, o.sku, window(o.order_time, '1 day')
```

For a fact table that ingests indefinitely, prefer the windowed form sized to a realistic reprocessing lag — unbounded state grows the checkpoint forever.

### ⚠️ The gap dedup-per-view doesn't close

Because `online_sales_enriched` and `instore_sales_enriched` are **separate flows with separate checkpoints** (§7), each one's dedup state only ever sees its own source. It cannot catch the same logical event arriving through *both* channels — e.g. a bug that double-records one transaction into both source systems. Per-flow dedup is structurally blind to cross-flow duplicates. Catching that requires a further dedup pass reading `STREAM(fact_sales)` downstream of the fan-in, not a fix inside either view. This follows from the checkpoint-independence mechanics in §7 rather than being a separately documented limitation — reasoned, not doc-quoted.

⭐ **Why not `AUTO CDC` for the fact dedup instead of `ROW_NUMBER`/`GROUP BY`?** `AUTO CDC` is for rows that represent *updates to the same entity* (most-recent-wins). A duplicated fact event isn't an update — it's the same immutable event observed twice, and there's nothing to sequence toward a "latest" version. `ROW_NUMBER`/windowed `GROUP BY` dedup is the append-only-stream tool; `AUTO CDC` is the keyed-upsert tool — the same split that puts facts and dimensions on different ingestion paths in the first place.

---

## 8. Backfilling from a different location — the `ONCE` flow ⭐

The natural question once a bronze table is live: *I have history sitting in another path — how do I get it in?*

⭐ **The answer is a one-time flow**, and it is purpose-built for exactly this:

```sql
-- Target declared empty — no AS query
CREATE OR REFRESH STREAMING TABLE bronze_events;

-- Live: new files from the landing zone
CREATE FLOW live_ingest AS INSERT INTO bronze_events BY NAME
SELECT * FROM STREAM read_files('s3://bucket/raw/events', format => 'json');

-- Backfill: historical archive, different path, read ONCE as a batch
CREATE FLOW history_backfill AS INSERT INTO ONCE bronze_events BY NAME
SELECT * FROM read_files('s3://bucket/archive/2024/', format => 'json');
```

Python equivalent: `@dp.append_flow(target="bronze_events", once=True)`.

### Why this is the correct shape

| Property | Why it matters |
|---|---|
| `ONCE` = *"a batch query whose data should be inserted into the target only once, **unless the target is fully refreshed**"* | ⭐ It **replays on full refresh** — so the backfill isn't silently lost the way a manual `INSERT` is (§9) |
| **No `STREAM`** in the `ONCE` branch | Deliberately a batch read. Adding `STREAM` is an error |
| **Separate checkpoints** | The archive path never pollutes the live path's file-discovery state |
| One target, two flows | No second table to reconcile, no `UNION` |

### The alternatives, and why they're worse

**Copy the archive files into the watched path.** Works — Auto Loader tracks files seen, not modification time (§2), so they get picked up on the next update. But it mixes your archive into your landing zone and there's no record of what was backfilled. Use `modifiedAfter` / `modifiedBefore` if you must bound a window this way.

**`COPY INTO` the streaming table.** ❌ Not possible — explicitly listed as an unsupported command against a streaming table.

**Hand-written `INSERT INTO`.** Possible, but fragile for this purpose — see §9.

⚠️ **Not fully confirmed for standalone STs.** The multi-flow form is documented under Lakeflow pipelines. The Databricks SQL `CREATE STREAMING TABLE` grammar does show `[ {flow_clause | AS query} ]`, which suggests a standalone ST accepts a flow clause too — but the *multi-flow backfill pattern* is only documented on the pipelines side. If your bronze table is a standalone DBSQL streaming table rather than pipeline-defined, verify before designing around it.

---

## 9. Ad-hoc DML — allowed, and more fragile than it looks ⚠️

Streaming tables are **not sealed**, which surprises most people. Straight from the docs:

> "You can use data manipulation language (DML) statements, including **insert, update, delete, and merge** statements, to modify streaming tables published to Unity Catalog."

### Three conditions

| Condition | Detail |
|---|---|
| **No schema evolution** | *"Evolving the table schema through DML commands like `INSERT INTO`, and `MERGE` is not supported."* Your statement must match the existing schema exactly |
| **Compute** | *"only in a shared Unity Catalog cluster or a SQL warehouse using Databricks Runtime 13.3 LTS and above"* |
| **`COPY INTO`** | ❌ unsupported, full stop |

### ⚠️ Two consequences that bite

**1. A full refresh erases it.** `REFRESH … FULL` *"truncates the table and processes all data available in the source."* Auto Loader's checkpoint has no idea your hand-inserted rows ever existed, so they vanish — silently and permanently.

⭐ **This is the whole argument for §8's `ONCE` flow over a manual `INSERT`:** the `ONCE` flow is *replayed* by a full refresh; a manual insert is *destroyed* by one.

**2. `UPDATE` / `DELETE` break downstream streams.** They produce non-append commits, and a streaming reader requires append-only input. Downstream needs:

```sql
CREATE OR REFRESH STREAMING TABLE downstream
AS SELECT * FROM STREAM read_stream('bronze_events', skipChangeCommits => true);
```

Plain `INSERT` is an append commit and is safe for downstream readers.

⭐ **Use DML as a repair tool — patching a handful of bad rows — never as an ingestion strategy.**

---

## 10. Resetting: full refresh vs. drop ⚠️

Two levels, and the difference is the difference between an inconvenience and data loss.

### Keep the table, reprocess everything

```sql
REFRESH STREAMING TABLE bronze_events FULL;
```

> "For streaming tables, a full refresh **truncates the table** and processes all data available in the source with the latest definition of the streaming table."

| What it does | |
|---|---|
| Truncates the table | every existing row goes |
| Resets the streaming checkpoint | every file in the source path is read again |
| Re-runs `ONCE` backfill flows | ✅ the backfill comes back |
| Destroys hand-written DML rows | ⚠️ they do not come back |

⚠️ **Two real dangers:**

1. ⭐ **Retention-limited sources make this irreversible.** Kafka past retention, or a landing zone whose files were aged out after ingestion — a full refresh truncates the table and *then* discovers the source can't refill it. This is why full refresh is the single most dangerous operation on a streaming table.
2. **A normal refresh will not reprocess old rows after a definition change.** Remove a `WHERE`, add a derived column — existing rows keep their old shape forever. `FULL` is the only thing that fixes that, and it's the classic exam trap: *"the team changed the query but old rows still look wrong."*

### Genuinely start over

```sql
DROP TABLE bronze_events;
```

Standalone streaming tables are backed by an **auto-created serverless pipeline**, and dropping the table is the supported removal path.

⚠️ **Not doc-confirmed:** whether the backing pipeline is torn down at the same time. Check the Pipelines UI after dropping rather than assuming.

For a **pipeline-defined** ST, removing the dataset from the source and running an update stops the pipeline maintaining it; drop the table itself to remove the data.

### Which do I actually want?

| Situation | Do this |
|---|---|
| New files land hourly-ish, cost matters | `SCHEDULE EVERY 1 HOUR` + directory listing |
| Frequent updates, high file volume | cron schedule (or continuous) + **file events** — listing cost is per-update |
| Sub-second latency | Lakeflow pipeline, **continuous** mode — not a schedule |
| Load history from another path | ⭐ **`CREATE FLOW … INSERT INTO ONCE`** |
| Patch a handful of bad rows | `INSERT` / `UPDATE` DML — knowing a full refresh erases it |
| Bulk-load files into an ST | never `COPY INTO` — unsupported |
| Query changed, old rows are wrong | `REFRESH … FULL` — nothing else reprocesses history |
| Truly start over | `DROP TABLE`, then recreate |

---

## 🔑 Takeaways

- ⭐⭐ **A streaming table is a *target*; flows supply it.** `AS SELECT … FROM STREAM()` is sugar for one append flow — the *flow* is append-only, not the table
- ⭐⭐ **Discovery mode is not a trigger.** Directory listing vs. file notification decides only *how* an update finds files; a `SCHEDULE`, a manual `REFRESH`, or continuous mode is what *starts* one
- ⚠️ Directory listing pays a full `LIST` **per update** — "refresh more often" and "directory listing" pull against each other
- ⭐ **`SCHEDULE EVERY` bottoms out at 1 HOUR** (1–72 hours / 1–31 days / 1–8 weeks). Sub-hourly needs `SCHEDULE CRON`
- **`ALTER STREAMING TABLE … ADD | ALTER | DROP SCHEDULE`** changes cadence without redefining; plain `ALTER TABLE` is unsupported
- ⭐ A scheduled ST is **`Trigger.AvailableNow` on a timer** — for real low latency use a **continuous** pipeline
- ⭐ **`AUTO CDC INTO` is the merge path**, and a table can't have both `AS SELECT` and an `AUTO CDC` flow
- ⚠️ **`AUTO CDC` requires a Lakeflow pipeline**, and its target **cannot be streamed from** — read its change data feed
- ⭐ **A cold-start `AUTO CDC` backfill rebuilds the whole history ordered by `SEQUENCE BY`**, not "latest key forward" — arrival order (and micro-batch boundaries) never affects the result
- ⭐ Transform in an intermediate **view**; shape the target with **`COLUMNS * EXCEPT`**
- ⭐ **Soft delete = omit `APPLY AS DELETE WHEN`** — but ⚠️ null delete payloads will wipe the row's columns
- ⭐ **Fan-in = multiple append flows, never `UNION`** — each flow keeps its own checkpoint
- ⭐⭐ **Star schema mapping: dimensions → `AUTO CDC` (keyed, idempotent under reprocessing) · facts → fan-in with `ROW_NUMBER`/windowed `GROUP BY` dedup in the view** (append flows have no key concept, so dedup and the point-in-time dimension-key lookup both belong in the per-source streaming view)
- ⚠️ **Per-flow dedup can't catch cross-flow duplicates** — same event via two fan-in sources needs a downstream dedup pass over the merged target
- ⭐⭐ **Backfill from another path = `CREATE FLOW … INSERT INTO ONCE`** — it *replays* on full refresh, unlike a manual insert which is *destroyed* by one
- ⚠️ **DML on an ST is allowed** (insert/update/delete/merge, no schema evolution, DBR 13.3 LTS+) but ⚠️ **`COPY INTO` is not**
- ⚠️ `UPDATE`/`DELETE` on an ST create non-append commits → downstream needs **`skipChangeCommits`**
- ⚠️⭐ **`REFRESH … FULL` truncates first, then reprocesses** — irreversible if the source has limited retention
- Only `FULL` reprocesses history after a **definition change** — the classic exam trap

---

## What could not be verified

- ⚠️ **What a standalone streaming table does with no `SCHEDULE` clause.** The syntax reference states only that "the schedule can be provided as part of the `CREATE` command" and never specifies the default. Observed behaviour — initial update at creation, then manual `REFRESH` only — is **not** a documented guarantee.
- ⚠️ **Whether a standalone (Databricks SQL) streaming table accepts multiple `CREATE FLOW` statements**, including the `ONCE` backfill flow. The DBSQL grammar shows `[ {flow_clause | AS query} ]`, but the multi-flow backfill pattern is documented only for Lakeflow pipelines.
- ⚠️ **Whether dropping a standalone streaming table also removes its auto-created serverless pipeline.** The docs confirm a pipeline is created per streaming table but say nothing about the drop-side lifecycle.
- ⚠️ **Whether `stream()` accepts an inline `SELECT` subquery** rather than a table/view name. The docs show only relation arguments and use intermediate views in every example, so §6 uses the view pattern. Not confirmed either way.
- ⚠️ **Exact behaviour when `APPLY AS DELETE WHEN` is omitted but the source contains delete events.** The docs state the clause is optional but do not specify the default. The soft-delete behaviour in §6 follows from upsert semantics and is **not** an explicitly documented guarantee — test it before relying on it.
- ⚠️ **The `CREATE OR REFRESH TEMPORARY STREAMING VIEW` keyword form** was not validated against a running pipeline; older material uses `CREATE TEMPORARY STREAMING LIVE VIEW` (the `LIVE` keyword has since been dropped).
- ⚠️ **The exact default micro-batch sizing for a cold-start `AUTO CDC` backfill** (plain Delta source vs. Auto Loader) is not published with concrete numbers. The ordering/correctness guarantee via `SEQUENCE BY` is documented; the internal rate-limiting defaults that decide how many micro-batches years of history gets split into are not.

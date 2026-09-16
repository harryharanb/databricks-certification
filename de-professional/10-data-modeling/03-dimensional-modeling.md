# 10.3 — Dimensional modeling ⭐⭐

> **Objective:** "Design **Dimensional Models** for analytical workloads, ensuring efficient querying and aggregation."

⚠️ **Entirely new.** The Associate stops at "gold = aggregated, business-aligned, fewest datasets." The Professional asks you to actually *model* it.

> **A note on sourcing:** dimensional modeling is a general data-warehousing discipline (Kimball), not a Databricks invention — the concepts below are standard. What's **Databricks-specific** is how the platform's features map onto them, and those parts are cited.

---

## Star schema

The default shape for analytical workloads:

```
              dim_date                dim_customer
                  │                        │
                  │                        │
   dim_product ───┼──►  FACT_SALES  ◄──────┤
                  │      ─────────         │
                  │      date_key          │
                  │      customer_key      │
              dim_store    product_key     │
                           store_key       │
                           quantity   ◄────┴── measures
                           amount              (additive facts)
```

| | **Fact table** | **Dimension table** |
|---|---|---|
| Contains | **Measures** (numeric, additive) + foreign keys | **Attributes** (descriptive) |
| Grain | One row per **business event** | One row per **entity** |
| Size | Large, grows continuously | Small, grows slowly |
| Change pattern | ⭐ **Append-mostly** | ⭐ **Updated in place or versioned** |

⭐ **Grain is the first design decision.** "One row per order line" and "one row per order" are different tables with different capabilities. Declare it before anything else.

---

## Mapping to Databricks features ⭐

The value of this objective isn't the theory — it's knowing which platform feature implements each part.

| Modeling concept | Databricks implementation |
|---|---|
| **Fact table** (append-only) | ⭐ **Streaming table** — refresh "only evaluates new rows … and appends only the new data" |
| **Dimension, no history** (SCD 1) | ⭐ **`AUTO CDC … STORED AS SCD TYPE 1`** |
| **Dimension, with history** (SCD 2) | ⭐ **`AUTO CDC … STORED AS SCD TYPE 2`** → adds `__START_AT` / `__END_AT` |
| **Pre-aggregated summary** | ⭐ **Materialized view** — incremental refresh |
| **Data layout for joins/filters** | ⭐ **Liquid clustering** on the join and filter keys |
| **Surrogate keys** | ⚠️ **Not on materialized views** — MVs support no identity/surrogate keys |

> AUTO CDC in detail: [`../01-python-and-testing/04-auto-cdc.md`](../01-python-and-testing/04-auto-cdc.md) · gold-layer object choice: [`../../de-associate/03-transformation/07-gold-layer-objects.md`](../../de-associate/03-transformation/07-gold-layer-objects.md)

⭐⭐ **The single most useful mapping: facts → streaming tables, dimensions → `AUTO CDC`, aggregates → materialized views.** Each matches the change pattern of what it holds.

---

## Slowly changing dimensions

| Type | Behaviour | Databricks |
|---|---|---|
| **SCD Type 1** | Overwrite. No history | `AUTO CDC … STORED AS SCD TYPE 1` |
| **SCD Type 2** | ⭐ **New row per change**, with validity range | `AUTO CDC … STORED AS SCD TYPE 2` |

```sql
CREATE OR REFRESH STREAMING TABLE dim_customer;

CREATE FLOW dim_customer_cdc AS AUTO CDC INTO dim_customer
FROM stream(customer_changes)
KEYS (customer_id)              -- the business key
SEQUENCE BY updated_at          -- handles out-of-order events
STORED AS SCD TYPE 2            -- adds __START_AT / __END_AT
```

⚠️ **`AUTO CDC INTO` is never standalone** — it's always the body of `CREATE FLOW <name> AS ...`, against a target declared empty first. Full syntax detail: [`../01-python-and-testing/04-auto-cdc.md`](../01-python-and-testing/04-auto-cdc.md).

⭐ **`SEQUENCE BY` is what makes this correct under real-world conditions.** CDC feeds arrive out of order; without an explicit sequencing column, "latest" is whatever landed last, which is not the same thing.

⚠️ **Fact tables must join to the dimension row that was current *at the time of the event*** — that's the whole point of Type 2. A join on `customer_id` alone silently picks up multiple versions. You need the event timestamp between `__START_AT` and `__END_AT`.

---

## Partitioning and clustering choices ⭐

### ⚠️ Sample question 3 `[OFFICIAL]`

> *A Delta table of content posts has schema:*
> `user_id LONG, post_text STRING, post_id STRING, longitude FLOAT, latitude FLOAT, post_time TIMESTAMP, date DATE`
>
> **Which column should be used for partitioning?**
>
> ⭐ **Answer: C — `date`**

Why the others fail:

| Column | Problem |
|---|---|
| `post_id` | ⚠️ **Unique per row** — one partition per record. Catastrophic small-file explosion |
| `user_id` | **High cardinality**, and skewed — a few heavy users dominate |
| `post_time` | ⚠️ **A TIMESTAMP** — partitions to the second. Far too granular |
| ⭐ **`date`** | ⭐ **Low cardinality, evenly distributed, and how the data is actually queried** |

> ⭐⭐ **The rule: partition on a LOW-cardinality column that matches the query filter — typically a date.** Partitioning on anything high-cardinality creates more problems than it solves.

⭐ **But for a table you're designing today, prefer liquid clustering over partitioning entirely** — Databricks recommends it for all new tables, and clustering keys can be changed later while partition keys cannot. See [`02-clustering-vs-partitioning.md`](02-clustering-vs-partitioning.md).

### Practical layout for a star schema

| Table | Layout |
|---|---|
| **Fact** | ⭐ **Cluster by the date key and the highest-cardinality filter key** |
| **Dimension** | Cluster by the **business key** used in joins |
| ⚠️ Any table | ⚠️ Keep clustering keys within the **first 32 columns** — statistics only cover those by default |

> Data skipping and the 32-column limit: [`../06-cost-performance/02-data-skipping.md`](../06-cost-performance/02-data-skipping.md)

---

## Normalization: how far?

| | Star (denormalized dimensions) | Snowflake (normalized) |
|---|---|---|
| Joins per query | ⭐ **Fewer** | More |
| Storage | Higher | Lower |
| Query performance | ⭐ **Better** | Worse |
| Maintenance | Simpler | More consistent |

⭐ **Prefer the star.** On a lakehouse, storage is cheap and joins are the expensive part — the classic normalization argument (saving disk) no longer holds, while the cost of extra joins is real.

---

## 🔑 Remember

- ⭐ **Grain first** — one row per *what?* — before any other decision
- **Facts** = measures + foreign keys, large, append-mostly. **Dimensions** = attributes, small, slowly changing
- ⭐⭐ **Facts → streaming tables · Dimensions → `AUTO CDC` · Aggregates → materialized views**
- **SCD 1** overwrites; ⭐ **SCD 2 versions**, adding **`__START_AT` / `__END_AT`**
- ⭐ **`SEQUENCE BY` handles out-of-order CDC events** — without it "latest" is just "last arrived"
- ⚠️ Joining a fact to an SCD 2 dimension needs the **event time between `__START_AT` and `__END_AT`**, not just the key
- ⚠️ **Materialized views support no identity or surrogate keys**
- ⭐⭐ **Partition on LOW cardinality (a date), never on IDs or timestamps** — sample Q3
- ⭐ For new tables, prefer **liquid clustering over partitioning** — keys stay changeable
- Keep clustering keys in the **first 32 columns** so statistics cover them
- ⭐ **Prefer star over snowflake** — storage is cheap, joins are not

# 1.5 — Structured Streaming vs. Lakeflow Declarative Pipelines ⭐

> **Objectives:** "**Compare Spark Structured Streaming and Lakeflow Spark Declarative Pipelines** to determine the optimal approach for building scalable ETL pipelines." · *(sample Q2)* "Understand Spark Structured Streaming behaviour and determine the optimal approach for **production SLA-ready pipelines**."

The Associate teaches the ETL stack layers (managed connectors → pipelines → Structured Streaming) and says *"start with the most managed layer."* The Professional asks you to justify the choice.

---

## The comparison ⭐⭐

| | **Structured Streaming** | **Lakeflow Declarative Pipelines** |
|---|---|---|
| **Paradigm** | ⭐ **Imperative** — you write the flow | ⭐ **Declarative** — you declare datasets |
| **Checkpoints** | ⭐ **You manage** paths and lifecycle | ⭐ **Managed for you** |
| **Orchestration** | You build it | Built in — dependency graph inferred |
| **Data quality** | Hand-rolled | ⭐ **Expectations** (warn / drop / fail) |
| **Retries** | You configure them | Built in |
| **Lineage** | You track it | ⭐ **Automatic** |
| **Observability** | Streaming Query Listener | ⭐ **Event log** |
| **CDC** | Hand-rolled `MERGE` | ⭐ **`AUTO CDC`** |
| **Autoscaling** | Cluster config | Automatic |
| **Control** | ⭐ **Total** | Bounded by the framework |
| **Sinks** | ⭐ **Any Spark sink** | Delta / streaming tables / MVs |

⭐⭐ **Choose Structured Streaming when you need something the framework doesn't offer** — a non-Delta sink, custom state handling, `foreachBatch` with arbitrary logic, or precise checkpoint control. **Otherwise choose pipelines**, because everything in the middle column is work you'd otherwise do yourself and then maintain.

---

## Deciding

```
Do you need a sink pipelines don't support,
or arbitrary per-batch logic (foreachBatch)?
   ├─ YES → Structured Streaming
   └─ NO  → Do you need CDC / SCD handling?
             ├─ YES → PIPELINES (AUTO CDC)
             └─ NO  → Do you need declarative quality gates,
                      lineage and managed retries?
                       ├─ YES → PIPELINES
                       └─ NO  → either; prefer PIPELINES
                                (less to maintain)
```

⚠️ **They compose.** A pipeline can contain Structured Streaming reads — `spark.readStream.format("cloudFiles")` inside `@dp.table` is exactly that. The choice is about *who owns orchestration and state*, not about which API you type.

---

## Triggers and SLAs ⭐

The Associate covers which triggers exist. The Professional asks you to **tune them to meet a latency SLA**.

| Trigger | Behaviour |
|---|---|
| ⭐ **`AvailableNow`** | Process everything available, then stop. Batch semantics, incremental state |
| **`ProcessingTime(interval)`** | Micro-batch at a fixed interval |
| **`Continuous(interval)`** | Continuous processing |
| `Once` | Deprecated → use `AvailableNow` |

⚠️ **On serverless: `AvailableNow` only.** `ProcessingTime` and `Continuous` are unsupported — see [`../../de-associate/01-platform/08-serverless-limitations.md`](../../de-associate/01-platform/08-serverless-limitations.md).

### ⚠️ Sample question 2 `[OFFICIAL]`

> *A Structured Streaming job processes each microbatch in under 3 seconds normally, but during peak hours execution becomes inconsistent, sometimes exceeding 30 seconds. The trigger interval is 10 seconds. Records must be processed in **under 10 seconds**.*
>
> ⭐ **Answer: B — decrease the trigger interval to 5 seconds; triggering batches more frequently may prevent records from backing up and large batches from causing a spill.**

⚠️ **Option C is nearly word-for-word identical** — same "decrease the trigger interval to 5 seconds," different justification: *"allows idle executors to begin processing the next batch while longer-running tasks from previous batches finish."*

⭐⭐ **That reasoning is wrong. Micro-batches are sequential — a new batch does not start while the previous one is still running.** The benefit of a shorter interval is *smaller batches*, which reduces backlog and spill. It is not parallel batch execution.

Why the other two fail:

| Option | Problem |
|---|---|
| **A** — `Trigger.Once` + a job every 8 seconds | `Trigger.Once` processes *all* available data in one batch — the opposite of smaller batches. And it's deprecated |
| **D** — "trigger interval cannot be modified without modifying the checkpoint directory" | ⚠️ **False.** Trigger interval is a query option, not checkpoint state. It changes freely between restarts |

> ⭐⭐ **This question rewards knowing *why*, not *what*.** Two options give the identical action; only the reasoning separates them. Expect more of this at Professional level.

---

## SLA tuning levers

| Symptom | Lever |
|---|---|
| ⭐ **Batches exceeding the interval, backlog growing** | ⭐ **Shorten the trigger interval** — smaller batches |
| Spill during peak batches | Smaller batches; raise shuffle partitions |
| Large input bursts | `maxFilesPerTrigger` / `maxBytesPerTrigger` to cap batch size |
| Need throughput, not latency | **Lengthen** the interval — fewer, larger batches |
| Backlog visibility | `numFilesOutstanding` / `numBytesOutstanding` |

⭐ **Latency and throughput pull in opposite directions.** Shorter intervals cut latency and raise per-batch overhead; longer ones do the reverse. The SLA decides which.

---

## 🔑 Remember

- ⭐⭐ **Structured Streaming = imperative, you own checkpoints and orchestration. Pipelines = declarative, framework owns them**
- Pipelines add ⭐ **expectations, lineage, managed retries, the event log, and `AUTO CDC`**
- ⭐ **Choose Structured Streaming for unsupported sinks, custom state, or `foreachBatch`** — otherwise pipelines
- ⚠️ **They compose** — a pipeline can contain Structured Streaming reads
- ⚠️ Serverless supports **`AvailableNow` only**
- ⭐⭐ **Micro-batches are SEQUENTIAL** — a shorter interval means *smaller batches*, **not parallel batches** (sample Q2, distractor C)
- ⚠️ **Trigger interval is NOT checkpoint state** — it can change between restarts (Q2, distractor D)
- ⭐ **Shorter interval → lower latency, more overhead. Longer → the reverse**

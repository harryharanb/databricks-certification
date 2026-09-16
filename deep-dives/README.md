# Deep dives

Answers to *"but how does that actually work?"* — the mechanics behind things the study notes state as facts.

> ### 📎 Nothing here is *required* for the exam
>
> The seven domain folders are **exam-scoped**: they cover what the objectives ask for, at the depth the objectives ask for. This folder is deliberately **outside** that scope.
>
> **Every domain file remains complete for exam purposes without these pages.** Deep dives are additive, never load-bearing.
>
> ⚠️ **One exception to be aware of:** deep dives 3 and 4 are *references* that span both tracks, so parts of them restate Associate material rather than going beyond it. Their banners mark which sections are exam scope and which aren't.

## Index

| # | Deep dive | Extends | Answers |
|---|---|---|---|
| 1 | [Materialized view incremental refresh](01-mv-incremental-refresh.md) | [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md) | The MV definition is just a `SELECT` with no primary key — so how does `TRIGGER ON UPDATE` know what changed? Can it produce duplicates? Can it mimic SCD Type 1? |
| 2 | [Authentication & access](02-auth-and-access.md) | [`../de-associate/07-governance/`](../de-associate/07-governance/) · [`../de-associate/05-cicd/`](../de-associate/05-cicd/) | Which auth method for whom (OAuth federation / M2M / U2M / PAT), and what to actually grant a platform admin, workspace admin, data engineer, ops user, and service principal. |
| 3 | [Read/write APIs & merge targets](03-read-write-apis-and-merge-targets.md) | [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) | `spark.read` / `readStream` / `write` / `writeStream` across files, tables, Kafka, JDBC and Auto Loader — why `cloudFiles` is a source and never a sink, and whether a streaming target is always append-only. The **DataFrame-API** half, ending at `foreachBatch` + `MERGE`. |
| 4 | [Streaming tables](04-streaming-tables.md) | [`../de-associate/02-ingestion/06-streaming-tables.md`](../de-associate/02-ingestion/06-streaming-tables.md) · [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md) | The **declarative SQL** half, and the home for all streaming-table material. A table is created — then what *starts* it? Why directory listing isn't a trigger, how to schedule a refresh, `CREATE FLOW` / `AUTO CDC` / soft deletes, backfilling history from another path with a `ONCE` flow, what ad-hoc DML really does, and how to reset without losing data. |
| 5 | [Performance tuning](05-performance-tuning.md) | [`../de-associate/06-troubleshooting/03-skew-shuffle-spill.md`](../de-associate/06-troubleshooting/03-skew-shuffle-spill.md) | The home for performance-tuning material beyond what the exam needs. Starts with salting: how to actually implement it for a skewed join vs. a skewed aggregation, and why a plain `repartition` on key + random looks like salting but doesn't survive a downstream join/groupBy. |
| 6 | [Disaster recovery across regions](06-disaster-recovery.md) | [`../de-professional/10-data-modeling/05-clone.md`](../de-professional/10-data-modeling/05-clone.md) · [`../de-associate/05-cicd/02-bundles-intro.md`](../de-associate/05-cicd/02-bundles-intro.md) | Not an exam objective in either track, but reuses two that are: deep clone as the data-replication primitive, DABs targets as the config-replication mechanism. Active-passive vs. active-active, what needs replicating, managed DR vs. DIY, DR prep time vs. the actual failover sequence, failback, and why DR doesn't protect against data corruption. |
| 7 | [Lakeflow Connect database CDC](07-lakeflow-connect.md) | [`../de-associate/02-ingestion/07-lakeflow-connect.md`](../de-associate/02-ingestion/07-lakeflow-connect.md) | The five CDC components in one architecture diagram — source database, network path, and every UC-governed piece together — why the "bronze" destination is already SCD-merged rather than a raw event log, and the bundle-schema constraints that only surface on an actual deploy. |

## Why these live here and not in the domain folders

**Domain folders have a contract:** *"here is what you need for N% of the exam."* Engine internals dilute that. The first deep dive was originally an appendix in `07-gold-layer-objects.md` and grew to **40% of the file** — meaning the week before the exam you'd scroll past 149 lines of refresh-engine mechanics to reach the comparison table you actually needed.

**Deep dives are usually cross-cutting.** The MV one touches Domain 3 (materialized views), Domain 2 (streaming tables), Domain 7 (informational constraints) and the `lakehouse/` code. Filing it under any single domain is arbitrary.

**Domain folders have a uniform shape** — numbered topics → `CHEATSHEET.md` → `SELF-CHECK.md`. Appendices would land in some folders and not others.

## What belongs here vs. in a domain folder

| Situation | Where it goes |
|---|---|
| *"This is deeper than the exam needs"* | ⬅️ **here** |
| *"This is what the exam needs, and the notes had it wrong"* | **domain folder** — fix it in place |
| *"This is exam-relevant nuance"* | **domain folder** |
| *"This is a cross-cutting mechanism behind several domains"* | ⬅️ **here** |

The distinction that matters: the [serverless JDBC correction](../de-associate/02-ingestion/08-jdbc-rest.md) was detailed, but it **corrected exam-relevant material** — so it stayed in the domain file. Depth alone doesn't qualify something as a deep dive; being *out of exam scope* does.

## Conventions

Each deep dive:

1. Opens with a **"Not required for the exam"** banner naming what the domain file already covers
2. States which files it **extends**, with links back
3. Is linked from a **"Going deeper"** section at the end of the domain file it extends
4. **Flags what could not be verified** rather than filling gaps with plausible guesses

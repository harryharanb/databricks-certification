# Deep dives

Answers to *"but how does that actually work?"* — the mechanics behind things the study notes state as facts.

> ### 📎 Nothing here is *required* for the exam
>
> The seven domain folders are **exam-scoped**: they cover what the objectives ask for, at the depth the objectives ask for. This folder is deliberately **outside** that scope.
>
> **Every domain file remains complete for exam purposes without these pages.** Deep dives are additive, never load-bearing.
>
> ⚠️ **One exception to be aware of:** deep dive 3 is a *reference* that spans both tracks, so its early sections restate Associate material rather than going beyond it. Its banner marks which sections are exam scope and which aren't.

## Index

| # | Deep dive | Extends | Answers |
|---|---|---|---|
| 1 | [Materialized view incremental refresh](01-mv-incremental-refresh.md) | [`../de-associate/03-transformation/07-gold-layer-objects.md`](../de-associate/03-transformation/07-gold-layer-objects.md) | The MV definition is just a `SELECT` with no primary key — so how does `TRIGGER ON UPDATE` know what changed? Can it produce duplicates? Can it mimic SCD Type 1? |
| 2 | [Authentication & access](02-auth-and-access.md) | [`../de-associate/07-governance/`](../de-associate/07-governance/) · [`../de-associate/05-cicd/`](../de-associate/05-cicd/) | Which auth method for whom (OAuth federation / M2M / U2M / PAT), and what to actually grant a platform admin, workspace admin, data engineer, ops user, and service principal. |
| 3 | [Read/write APIs & merge targets](03-read-write-apis-and-merge-targets.md) | [`../de-associate/02-ingestion/`](../de-associate/02-ingestion/) · [`../de-professional/01-python-and-testing/04-auto-cdc.md`](../de-professional/01-python-and-testing/04-auto-cdc.md) | `spark.read` / `readStream` / `write` / `writeStream` across files, tables, Kafka, JDBC and Auto Loader — why `cloudFiles` is a source and never a sink, and whether a streaming target is always append-only. Ends at `AUTO CDC`, soft deletes and SCD Type 1. |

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

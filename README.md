# Databricks

Certification study material and a working Databricks project, in one repo.

Two things live here, and they're deliberately separate:

- **Certification tracks** — exam-scoped study notes, one folder per certification
- **Shared material** — code and deep dives that aren't tied to any single exam

```
.
├── de-associate/     ← Data Engineer Associate (May 2026 exam)      } tracks
├── de-professional/  ← Data Engineer Professional (July 2026 exam)  }
├── lakehouse/        ← runnable Databricks bundle project      } shared
├── deep-dives/       ← "how does that actually work?"          } across tracks
└── README.md         ← you are here
```

---

## 🎓 [`de-associate/`](de-associate/) — Data Engineer Associate

Complete preparation for the **Databricks Certified Data Engineer Associate** exam, built against the official guide (**exam version May 4, 2026**) from ~90 Databricks docs pages.

> ⚠️ The May 2026 revision was a major overhaul — 5 sections became 7, Governance shrank from ~⅓ of the exam to 15%, and Delta Sharing and Lakehouse Federation were removed entirely. **Study material written before May 2026 will mislead you.**

| | |
|---|---|
| **Coverage** | All 7 domains, 100% of the exam outline |
| **Study files** | 78 markdown files — one folder per domain, one file per topic |
| **Self-check** | 372 recall questions with answers |
| **Practice exams** | 2 × 45 questions, official weighting, separate answer keys |

Every domain folder has the same shape: **numbered topic files → `CHEATSHEET.md` → `SELF-CHECK.md`**.

**→ [Start here](de-associate/README.md)** for domain weightings, the objective checklist, and a 4-week plan.

**Straight to the cheat sheets** (the whole exam in ~35 minutes):
[Platform](de-associate/01-platform/CHEATSHEET.md) · [Ingestion](de-associate/02-ingestion/CHEATSHEET.md) · [Transformation](de-associate/03-transformation/CHEATSHEET.md) · [Lakeflow Jobs](de-associate/04-lakeflow-jobs/CHEATSHEET.md) · [CI/CD](de-associate/05-cicd/CHEATSHEET.md) · [Troubleshooting](de-associate/06-troubleshooting/CHEATSHEET.md) · [Governance](de-associate/07-governance/CHEATSHEET.md)

---

## 🎓 [`de-professional/`](de-professional/) — Data Engineer Professional

A **delta over the Associate**, built against the official guide (**exam version July 3, 2026**). Only what the Professional exam *adds* is written here; everything shared links back to `de-associate/`.

| | |
|---|---|
| **Exam** | **59** questions · **120** minutes · **10** sections · ~1 year experience |
| ⚠️ **Weightings** | **None published** — unlike the Associate. Prioritise by volume of new material |
| **Objectives** | 38 total — **27 new**, 11 already covered |

**→ [`00-DELTA-MAP.md`](de-professional/00-DELTA-MAP.md)** is the place to start: every objective marked *new* or *already covered*, with a destination. It's how you avoid re-reading what you know.

⭐ **Biggest change:** Delta Sharing and Lakehouse Federation were **removed from the Associate** in May 2026 and are **core Professional content**. They moved up a level rather than disappearing.

Entirely new sections: **§4 Sharing & Federation** · **§10 Data Modeling**. Mostly new: **§1 Python & testing** · **§5 Monitoring** · **§7 Security & compliance**.

*Further tracks (Data Analyst, ML, …) get their own sibling folder.*

---

## 🧱 [`lakehouse/`](lakehouse/) — runnable code

A **single Databricks bundle project** — one `databricks.yml`, deployable to dev/test/prod. Not a pile of snippets: a real project that grows as more material is covered.

```
lakehouse/
├── databricks.yml         variables + dev/test/prod targets
├── resources/             jobs, pipelines, schemas, volumes
├── connections/           UC connections — the bit bundles CAN'T deploy
├── src/setup/             bootstrap + 3-wave sample data generator
├── src/ingestion/         Auto Loader · COPY INTO · Lakeflow Connect · JDBC
├── ci/                    sample GitHub Actions (deliberately not activated)
└── docs/                  promotion runbook: UI → code
```

**Why one project rather than code inside each domain folder?** A bundle requires exactly one `databricks.yml` at a project root. Per-domain bundles couldn't reference each other, which defeats the "one codebase, many targets" model. Domain folders are *exam-syllabus* divisions; real pipelines cut straight across them.

The sample data arrives in three deliberate waves so specific behaviour becomes **observable rather than described**:

| Wave | What lands | What you see |
|---|---|---|
| 1 | 10 clean rows | Re-run the ingest → count unchanged (exactly-once) |
| 2 | 2 malformed rows | They appear in `_rescued_data`, not dropped |
| 3 | A new column | Stream **fails** with `UnknownFieldException`, then a restart resumes |

That wave-3 failure is by design — it's how Auto Loader hands you the evolved schema.

⚠️ **Schema-validated, not executed against a live workspace.** The config passes `bundle validate` and the official bundle JSON schema, but nothing here has run against real infrastructure. Expect to fix small things on first run.

**→ [Project README](lakehouse/README.md)** for setup and the domain→code map.

---

## 🔬 [`deep-dives/`](deep-dives/) — how things actually work

Answers to *"but how does that actually work?"* — the mechanics behind facts the study notes simply state.

> ⚠️ **None of it is required for any exam.** Certification folders are exam-scoped and stay **complete without these pages**. Deep dives are additive, never load-bearing.

| # | Deep dive | Answers |
|---|---|---|
| 1 | [MV incremental refresh](deep-dives/01-mv-incremental-refresh.md) | An MV definition is just a `SELECT` with no primary key — so how does `TRIGGER ON UPDATE` know what changed? Can it produce duplicates? Can it mimic SCD Type 1? |
| 2 | [Authentication & access](deep-dives/02-auth-and-access.md) | Which auth method for whom — OAuth federation, M2M, U2M, PATs — and what to actually grant a platform admin, workspace admin, data engineer, ops user, and service principal. |
| 3 | [Read/write APIs & merge targets](deep-dives/03-read-write-apis-and-merge-targets.md) | Why there's no `spark.write`, why `cloudFiles` can't be a sink, and whether a streaming target is always append-only. The DataFrame-API half, ending at `foreachBatch` + `MERGE`. |
| 4 | [Streaming tables](deep-dives/04-streaming-tables.md) | A streaming table is created — then what *starts* it? Why directory listing isn't a trigger, scheduling refreshes, `CREATE FLOW` / `AUTO CDC` / soft deletes, backfilling history from another path, what ad-hoc DML really does, and how to reset without losing data. |

They live outside the certification folders because they're usually **cross-cutting** (the MV one touches three domains and the code), and because engine internals dilute a folder whose contract is *"what you need for N% of the exam."*

The rule: **depth alone doesn't qualify something as a deep dive — being out of exam scope does.** Corrections to exam-relevant material get fixed in place instead.

---

## How the pieces fit

```
   de-associate/          lakehouse/              deep-dives/
   ───────────            ─────────               ──────────
   Learn the concept  →   Run it for real    →    Understand the
   at exam depth          against a workspace     mechanism underneath

   "MVs refresh           "here's a pipeline      "row tracking on the
    incrementally"         that does it"           source is how"
```

Study notes link out to the code that demonstrates them; the code links back to the notes that explain it; deep dives link to both.

---

## Notes

- **Cloud:** AWS throughout (S3, SNS/SQS, IAM) — matches the docs the notes were built from.
- **Currency:** everything reflects Databricks docs as of **August 2026**. Terminology moves fast here — Repos → Git Folders, Asset Bundles → Declarative Automation Bundles, DLT → Lakeflow Spark Declarative Pipelines, Workflows → Lakeflow Jobs.
- **Sourcing:** study notes quote official documentation directly where wording matters, and **flag explicitly when something couldn't be verified** rather than filling the gap with a plausible guess.

# CLAUDE.md

Guidance for Claude Code working in this repo. `README.md` is the human entry point — this file is the
part that isn't obvious from reading the tree.

## What this repo is

Databricks **certification study material** plus **one runnable Databricks project**. It is documentation-heavy:
most work here is writing or correcting markdown, not shipping code.

```
de-associate/     Data Engineer Associate  — exam version May 4, 2026   } tracks (exam-scoped)
de-professional/  Data Engineer Professional — exam version July 3, 2026 }
lakehouse/        one Databricks bundle project        } shared, not exam-scoped
deep-dives/       "how does that actually work?"       }
exports/          rendered PDFs — GITIGNORED, regenerate, never commit
```

## The rule that matters most: sourcing discipline

**Quote official documentation where the wording carries meaning, and flag what you could not verify
rather than filling the gap with a plausible guess.** Files carry explicit *"What could not be verified"*
sections. This is the repo's core value proposition — a confident-sounding invention costs more here than
an admitted gap.

Corollary: don't smooth over an inconsistency you find. Surface it. (See *Known open items* below.)

## Currency and naming

Everything reflects Databricks docs as of **August 2026**. Terminology moved recently and the old names
still appear in third-party material — use the current ones:

| Old | Current |
|---|---|
| Repos | Git folders |
| Databricks Asset Bundles (DABs) | Declarative Automation Bundles |
| Delta Live Tables (DLT) | Lakeflow Spark Declarative Pipelines |
| Workflows | Lakeflow Jobs |
| `APPLY CHANGES` | `AUTO CDC` |

⚠️ The Associate exam's **May 2026 revision was an overhaul** — 5 domains became 7, Governance dropped from
~⅓ to 15%, and Delta Sharing + Lakehouse Federation were **removed from Associate and are now core
Professional content**. Material written before May 2026 will mislead you. Don't import claims from it.

Cloud is **AWS throughout** (S3, SNS/SQS, IAM) — matches the docs the notes were built from.

## Track conventions

**Every domain folder has the same shape**, and it is load-bearing:

```
NN-domain/
├── README.md          official objectives verbatim + weighting + topic table
├── 01-topic.md …      numbered topic files
├── CHEATSHEET.md      "read this in the last 5 minutes"
└── SELF-CHECK.md      recall questions, answers behind a `<details>` block
```

Adding or renaming a topic file means updating **the domain README's topic table** and usually
`SELF-CHECK.md`. They drift silently otherwise.

**Topic file shape:** `# N.M — Title`, then a blockquoted `> **Objective:**` lifted from the official exam
guide, `---` between sections, ⭐ marking high-yield facts.

**`de-professional/` is a delta over `de-associate/`.** Only what the Professional exam *adds* is written
there; anything shared **links back** to the Associate file instead of restating it. Don't duplicate.
`00-DELTA-MAP.md` is the index of every objective marked *new* or *already covered* — keep it in sync.
The Professional exam publishes **no weightings**; don't invent any.

## `deep-dives/` — what qualifies

Only **out-of-exam-scope** material. Depth alone does not qualify something as a deep dive.

- *"Deeper than the exam needs"* / *"cross-cutting mechanism"* → deep dive
- *"Exam-relevant, and the notes had it wrong"* → **fix it in the domain file in place**

Each deep dive opens with a *not required for the exam* banner, names the files it **extends**, is linked
from a **"Going deeper"** section at the end of that domain file, and flags what couldn't be verified.
Domain folders must stay **complete without them**.

## `lakehouse/` — the code

**One bundle, one `databricks.yml`, at the project root. Never create a second one.** Per-domain bundles
can't reference each other; domain folders are exam-syllabus divisions, real pipelines cut across them.

- `resources/*.yml` — one file per job/pipeline/schema group, pulled in via `include:`
- `src/**` — files prefixed `a_`, `b_`, `c_` **denote execution order**, not alphabetical tidiness
- `connections/` — UC connections **cannot be deployed by a bundle**; `bootstrap-connections.sh` creates
  them out of band before deploy
- `ci/` — sample GitHub Actions, **deliberately not activated**

Bundle specifics worth not relearning:

- There are only **two modes** — `development` and `production`. `test` is a *target* using development
  mode with a `name_prefix` preset, not a third mode.
- Variable precedence (first match wins): `--var` → `BUNDLE_VAR_*` → `variable-overrides.json` →
  `targets.<t>.variables` → `default`.
- **`lookup:` is deliberately avoided** — it resolves against a live workspace and breaks
  `bundle validate` offline and in CI. The reasoning is a comment in `databricks.yml`; don't "fix" it.
- Prod connection names are **explicit overrides, not derived from `${bundle.target}`** — real platform
  teams don't name things by convention. Also deliberate.

⚠️ **Schema-validated, never executed against a live workspace.** The config passes `bundle validate` and
the official bundle JSON schema, and nothing more. Do not describe any of it as tested, working, or
verified against real infrastructure.

## Databricks CLI

Load the `databricks-core` skill plus the matching product skill before Databricks work.

**Never auto-select a profile.** Pass `--profile <name>` and let the user choose, even when only one
profile exists. Each Bash call is a separate shell, so `export DATABRICKS_CONFIG_PROFILE=…` on its own
line does not carry over — use `--profile` or `&&`-chain it.

## Known open items (as of 2026-08-26)

Found but not fixed — confirm they still apply before acting:

1. `lakehouse/databricks.yml` declares `warehouse_id` with `default: ""`, no target overrides it, and
   `resources/job-ingestion.yml` passes it unguarded into `sql_task.warehouse_id`. Deploying any target
   as-is sends an empty warehouse ID.
2. `salesforce_connection` / `sqlserver_connection` are declared in `resources/pipeline-lakeflow-connect.yml`
   but overridden in the root `databricks.yml` targets. Intentional, but `bundle validate` was never run
   against it, so the cross-file resolution is unproven.
3. `de-professional/00-DELTA-MAP.md` states "38 objectives (27 new + 11 covered)" while its tables carry
   **50 rows** (30 new-only, 14 covered-only, 6 both).

# Databricks Certified Data Engineer Professional — Delta Study Guide

Preparation for the **Databricks Certified Data Engineer Professional** exam, based on the official guide, **exam version July 3, 2026**.

> ### 📌 This folder covers only what's NEW versus the Associate
>
> Roughly a third of the Professional outline is material you already have in [`../de-associate/`](../de-associate/). Rewriting it here would waste your time and create two copies to keep in sync.
>
> **Overlap topics link back to the Associate notes.** New topics are written in full, to the same depth.
>
> ⭐ **Start with [`00-DELTA-MAP.md`](00-DELTA-MAP.md)** — every objective from the guide, marked *new* or *already covered*, with a destination. It's how you avoid re-reading what you know.
>
> ⭐ **Then keep [`notebooks/professional-reference.py`](notebooks/professional-reference.py) open while you read** — 144 runnable cells covering every Professional-only topic, one comment per command.

---

## Exam at a glance

| Item | Detail | vs. Associate |
|---|---|---|
| Scored questions | **59** multiple-choice | ↑ from 45 |
| Time limit | **120 minutes** (~2 min/question) | ↑ from 90 |
| Registration fee | USD 200 + local taxes | same |
| Delivery | Online proctored or test centre | same |
| Test aides | **None — including API documentation** | same |
| Prerequisites | None; **~1 year** hands-on recommended | ↑ from 6 months |
| Validity | 2 years | same |
| Sections | **10** | ↑ from 7 |

**Audience:** "advanced skills in building, optimizing, and maintaining **production-grade** data engineering solutions." Expertise across Delta Lake, Unity Catalog, Auto Loader, Lakeflow Spark Declarative Pipelines, Databricks Compute (including serverless), Lakeflow Jobs and the medallion architecture — plus **secure, reliable, cost-effective** ETL, **schema management, observability, governance and performance optimization**, streaming workloads, DevOps/CI-CD, and deployment via CLI, REST API and Asset Bundles.

---

## ⚠️ No section weightings are published

The Associate guide gives a percentage per section, which makes prioritisation easy. **The Professional guide gives none.** Any weighting you see quoted elsewhere is someone's guess.

So prioritise by **how much is new** and **how deep the objectives go** instead:

| Section | New material | Priority |
|---|---|---|
| **§1** Developing Code (Python & SQL) | ⭐⭐ Mostly new — 8 topics | **Highest** |
| **§4** Data Sharing and Federation | ⭐⭐ **Entirely new** | **Highest** |
| **§10** Data Modeling | ⭐⭐ **Entirely new** | **Highest** |
| **§7** Security and Compliance | ⭐ Mostly new | High |
| **§5** Monitoring and Alerting | ⭐ Mostly new | High |
| **§6** Cost & Performance | Partial | Medium |
| **§3** Transformation, Cleansing, Quality | Partial | Medium |
| **§9** Debugging and Deploying | Partial | Medium |
| **§2** Data Ingestion | Mostly covered | Low — skim |
| **§8** Data Governance | Mostly covered | Low — skim |

---

## The headline change

⭐ **Delta Sharing and Lakehouse Federation were *removed* from the Associate exam in May 2026 — and they are core Professional content (§4).**

They didn't leave the certification path. They moved up a level. If you studied for the Associate after May 2026, you were explicitly told to skip them; now they're back, in depth.

---

## Sections

| # | Section | Folder | State |
|---|---|---|---|
| 1 | Developing Code for Data Processing (Python and SQL) | [`01-python-and-testing/`](01-python-and-testing/) | ⭐⭐ Mostly new |
| 2 | Data Ingestion & Acquisition | [`02-ingestion/`](02-ingestion/) | Mostly links |
| 3 | Data Transformation, Cleansing, and Quality | [`03-transformation/`](03-transformation/) | Partial |
| 4 | Data Sharing and Federation | [`04-sharing-federation/`](04-sharing-federation/) | ⭐⭐ All new |
| 5 | Monitoring and Alerting | [`05-monitoring-alerting/`](05-monitoring-alerting/) | ⭐ Mostly new |
| 6 | Cost & Performance Optimization | [`06-cost-performance/`](06-cost-performance/) | Partial |
| 7 | Ensuring Data Security and Compliance | [`07-security-compliance/`](07-security-compliance/) | ⭐ Mostly new |
| 8 | Data Governance | [`08-governance/`](08-governance/) | Mostly links |
| 9 | Debugging and Deploying | [`09-debugging-deploying/`](09-debugging-deploying/) | Partial |
| 10 | Data Modeling | [`10-data-modeling/`](10-data-modeling/) | ⭐⭐ All new |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | |

---

## Recommended training (from the exam guide)

- **Instructor-led:** Advanced Data Engineering With Databricks
- **Self-paced** (Databricks Academy):
  - Advanced Techniques with Spark Declarative Pipeline
  - Databricks Data Privacy
  - Databricks Performance Optimization
  - Automated Deployment with Declarative Automation Bundles

---

## Suggested approach

1. **Read [`00-DELTA-MAP.md`](00-DELTA-MAP.md) first.** Anything marked 🔗 is already in your Associate notes — go and refresh it there rather than reading it twice.
2. **Work the ⭐⭐ sections first** — §1, §4, §10. They carry the most unfamiliar material.
3. **Then the ⭐ sections** — §7, §5.
4. **Skim §2 and §8** to confirm nothing has shifted since the Associate.
5. **`CHEATSHEET.md`** in the final week; `SELF-CHECK.md` cold.

⚠️ **Prerequisite honesty:** the Professional exam assumes the Associate content *cold*, not just recognised. It's an advanced exam over the same platform, not a different one. If any Associate `SELF-CHECK.md` still catches you out, fix that before starting here.

---

## Sources

Every objective is quoted verbatim from the official exam guide (July 3, 2026). Technical content is compiled from `docs.databricks.com/aws/en/` (crawled August 2026), cited inline per topic file. All **9 official sample questions** are incorporated in the relevant topics, marked `[OFFICIAL]`.

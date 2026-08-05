# 5.2 — Declarative Automation Bundles: What & Why

> **Objective:** **Deploy Declarative Automation Bundles** to **package, configure, and promote Lakeflow Jobs, Lakeflow Spark Declarative Pipelines, and other workspace assets** across dev, test, and prod environments.

> ⚠️ **Renamed: Databricks Asset Bundles (DABs) → Declarative Automation Bundles.** Both names — and the abbreviation **DABs** — appear in the docs and in exam answer choices.

---

## What they are ⭐

> "Declarative Automation Bundles (formerly known as **Databricks Asset Bundles**) are a tool to facilitate the adoption of **software engineering best practices**, including **source control, code review, testing, and continuous integration and delivery (CI/CD)**, for your data and AI projects."

⭐ **An infrastructure-as-code approach**, using **YAML templates alongside source code** to manage Databricks projects.

---

## What a bundle packages ⭐

A bundle includes:

| Component | Examples |
|---|---|
| **Infrastructure & workspace configuration** | Cloud infrastructure requirements, workspace settings |
| **Source files** | ⭐ **Notebooks, Python files** containing business logic |
| ⭐ **Resource definitions** | See below |
| **Tests** | ⭐ **Unit and integration tests** |

### Deployable resources ⭐

- ⭐ **Lakeflow Jobs**
- ⭐ **Lakeflow Pipelines**
- **Dashboards**
- **Model Serving endpoints**
- **MLflow Experiments**
- **MLflow registered models**

> ⭐ The objective names **Lakeflow Jobs and Lakeflow Spark Declarative Pipelines** specifically — those are the two to know cold.

---

## The core idea ⭐⭐

```
        ONE codebase in Git
                │
      ┌─────────┴─────────┐
      │  databricks.yml   │  ← declares resources + per-target overrides
      └─────────┬─────────┘
                │
   ┌────────────┼────────────┐
   ▼            ▼            ▼
  DEV         TEST         PROD
 target      target       target
```

> ⭐⭐ **"Promoting the same codebase across dev, test, and prod targets"** (objective 2's exact wording) is the whole point. You don't maintain three copies of a job — you maintain **one definition** plus **per-target overrides**.

---

## Configuration structure

- Bundle metadata is defined in **YAML**
- ⭐ **The primary configuration file is `databricks.yml`** — exactly one, at the project root
- Supplemented by **resource configuration files** (pulled in with `include`)
- ⭐ **The Databricks CLI validates, deploys, and runs bundles** using these specs

Detail in `03-databricks-yml.md`.

---

## Why bundles rather than the alternatives ⭐

The official sample question asks: *"A team wants a modular way to deploy, version, and orchestrate ETL pipelines in Databricks — enabling CI/CD and repeatability. Which feature supports this requirement?"*

⭐ **Keyed answer:** *"Use **DABs** to define resources and code assets, **version them in Git**, and **promote deployments across environments** through automated CI/CD actions."*

**Why the distractors fail:**

| Distractor | Why it's wrong |
|---|---|
| Models in Unity Catalog to represent ETL jobs, promoted via model aliases | Models version **ML models**, not pipeline infrastructure |
| Wheel libraries in UC Volumes bound to Jobs tasks | Versions **code artifacts** but not the **job/pipeline definitions** |
| Volume-mounted notebook + Jobs API, relying on **notebook revision history** as versioning | ⭐ **Notebook revision history is not source control** |

> ⭐ **The pattern:** the wrong answers all version *something*, but only bundles version **the resource definitions themselves** alongside the code.

---

## Bundles vs. Git Folders ⭐

Both appear in this domain; they solve different problems:

| | **Git Folders** | **Bundles** |
|---|---|---|
| Purpose | ⭐ **Source control of code** in the workspace | ⭐ **Deploy and promote resources** across environments |
| Scope | Notebooks and files | ⭐ **Jobs, pipelines, dashboards, models + code** |
| Where used | **Interactive development** in the UI | ⭐ **Automated CI/CD** |
| Artifact | A cloned repository | ⭐ **`databricks.yml`** |

> ⭐ They're complementary: **develop in a Git Folder → commit to Git → CI/CD deploys with a bundle.**

---

## 🔑 Remember

- ⭐ **Declarative Automation Bundles = formerly Databricks Asset Bundles (DABs)**
- ⭐ Purpose: bring **source control, code review, testing, and CI/CD** to data and AI projects
- ⭐ **Infrastructure-as-code with YAML alongside source code**
- A bundle packages: **infrastructure config · source files (notebooks, Python) · resource definitions · unit and integration tests**
- ⭐ Deployable resources: **Lakeflow Jobs · Lakeflow Pipelines · dashboards · model serving endpoints · MLflow experiments · MLflow registered models**
- ⭐ **Exactly one `databricks.yml` at the project root**
- ⭐ **The Databricks CLI validates, deploys, and runs bundles**
- ⭐⭐ Core idea: **one codebase, many targets** (dev/test/prod) via overrides
- ⭐ **Notebook revision history is NOT source control** — a recurring wrong answer
- ⭐ **Git Folders = version code · Bundles = deploy resources** (complementary)

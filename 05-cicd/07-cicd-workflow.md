# 5.7 — End-to-End CI/CD Workflow

> **Objective:** Understand the Databricks CLI to validate, deploy, and manage bundles and other workspace assets **in automated CI/CD workflows**.

---

## The seven-step flow ⭐

Databricks' recommended CI/CD flow:

| # | Step | What it means |
|---|---|---|
| 1 | ⭐ **Version** | Code in **Git** |
| 2 | **Code** | Develop using **notebooks or IDEs** |
| 3 | ⭐ **Build** | With **bundle configuration** |
| 4 | ⭐ **Deploy** | Via **external tools** (CI platform) |
| 5 | **Test** | With **automation** |
| 6 | **Run** | Jobs **programmatically** |
| 7 | **Monitor** | Workloads, to catch issues |

---

## Environment promotion ⭐⭐

> Use "**Declarative Automation Bundles to describe Databricks resources such as jobs and pipelines as source files**," enabling deployment across **development, staging, and production** environments through configured bundle settings.

```
   Developer                 CI/CD Pipeline               Environments
   ─────────                 ──────────────               ────────────

  Git Folder                    on PR:
  (own folder,          ┌──► bundle validate  ──► bundle plan
   feature branch)      │
       │                │
       ▼                │       on merge to main:
   Commit & Push        │    ┌──► bundle deploy -t dev  ───────► DEV
       │                │    │
       ▼                │    ├──► bundle deploy -t test ───────► TEST
  Pull Request  ────────┘    │         │
       │                     │         └──► automated tests
       ▼                     │
  Merge to main ─────────────┘
                             └──► bundle deploy -t prod ───────► PROD
                                  (service principal, mode: production)
```

> ⭐⭐ **The same `databricks.yml` and the same source code deploy to all three.** Only the **`--target`** changes — and with it the variables, mode, workspace host, and identity.

---

## Service principals ⭐⭐

> Databricks recommends leveraging **service principals rather than user credentials** for CI/CD.

> ⭐ And further: "**workload identity federation** for CI/CD authentication, which **eliminates the need for Databricks secrets**" — described as **the most secure authentication approach**.

**Why this matters across domains:**

| Domain | Connection |
|---|---|
| **Domain 5** | Production deployments should `run_as` a service principal |
| **Domain 7** | ⭐ "Reserve `MODIFY` access to production tables **exclusively for service principals**, not users" |
| **Domain 5 (prod mode)** | Without a service principal, production mode imposes extra path/permission validations |

> ⭐⭐ **Service principals are the consistent answer for anything automated.** If a scenario mentions production automation and offers "run as the developer's account" vs. "run as a service principal," it's the service principal.

---

## Supported CI/CD platforms ⭐

| Platform | Support |
|---|---|
| ⭐ **GitHub Actions** | A **purpose-built GitHub Action** for the deployment workflow |
| ⭐ **Azure DevOps** | Pipelines leveraging Azure DevOps integration |
| **Jenkins** | Supported as an alternative orchestration platform |

---

## A GitHub Actions sketch

```yaml
name: deploy-bundle

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: databricks/setup-cli@main

      - name: Validate
        run: databricks bundle validate --target prod

      - name: Deploy
        run: databricks bundle deploy --target prod --auto-approve
        env:
          DATABRICKS_HOST: ${{ secrets.DATABRICKS_HOST }}
          DATABRICKS_CLIENT_ID: ${{ secrets.DATABRICKS_CLIENT_ID }}
          DATABRICKS_CLIENT_SECRET: ${{ secrets.DATABRICKS_CLIENT_SECRET }}
```

> ⭐ Note **`--auto-approve`** — CI has no one to answer an interactive prompt.

---

## Best practices ⭐

From the official CI/CD page:

- ⭐ **Use Declarative Automation Bundles as the primary CI/CD tool**
- ⭐ **Implement version control for all infrastructure definitions**
- ⭐ **Automate testing** with tools like **pytest**
- ⭐ **Monitor production workloads** to identify and resolve issues rapidly

Plus, from adjacent docs:

- **Service principals** for production, ideally with **workload identity federation**
- ⭐ **One Git folder per developer** (Domain 5.1)
- **Grant to groups, not users** (Domain 7)

---

## How the domains connect ⭐

This domain is the glue between several others:

| Bundle deploys… | Covered in |
|---|---|
| **Lakeflow Jobs** (tasks, triggers, retries) | **Domain 4** |
| **Lakeflow Pipelines** (with expectations) | **Domain 3** |
| Tables/views/materialized views the jobs produce | **Domain 3** |
| Under Unity Catalog governance, run by a service principal | **Domain 7** |

> ⭐ A single realistic exam scenario could touch all four: *"a scheduled Lakeflow Job, defined in a bundle, deployed by CI/CD to a prod target, running as a service principal, writing to a UC-governed table."*

---

## 🔑 Remember

- ⭐ Seven steps: **Version → Code → Build → Deploy → Test → Run → Monitor**
- ⭐⭐ **Same codebase + same `databricks.yml`; only `--target` changes** between dev/staging/prod
- ⭐⭐ **Use service principals, not user credentials, for CI/CD**
- ⭐ **Workload identity federation eliminates the need for Databricks secrets** — the most secure approach
- ⭐ Supported platforms: **GitHub Actions (purpose-built action) · Azure DevOps · Jenkins**
- ⭐ **`--auto-approve`** is required for non-interactive CI deploys
- ⭐ Best practices: **bundles as the primary CI/CD tool · version all infrastructure definitions · automate testing (pytest) · monitor production**
- ⭐ **Bundles deploy Lakeflow Jobs and Pipelines** — this domain wires Domains 3, 4, and 7 together

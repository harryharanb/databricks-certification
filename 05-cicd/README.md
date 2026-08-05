# Domain 5 — Implementing CI/CD

**Weight: 10% · ~5 of 45 questions**

> ⚠️ **This is a brand-new section in the May 2026 exam.** CI/CD didn't exist as its own domain before. Note the renames baked into the objectives: **Databricks Repos → Git Folders** and **Databricks Asset Bundles → Declarative Automation Bundles**.

## Official objectives

1. **Manage your code development workflow within the Databricks workspace UI**, including **creating and switching between branches in Databricks Git Folders** (formerly Databricks Repos), **committing and pushing changes**, and **creating pull requests** using Databricks Git integration.
2. Understand **environment-specific configuration** using **Automation Bundle variables and overrides** while **promoting the same codebase across dev, test, and prod targets**.
3. **Deploy Declarative Automation Bundles** to **package, configure, and promote Lakeflow Jobs, Lakeflow Spark Declarative Pipelines, and other workspace assets** across dev, test, and prod environments.
4. Understand the **Databricks CLI** to **validate, deploy, and manage** Declarative Automation Bundles and other workspace assets in automated CI/CD workflows.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Git Folders ⭐ | [`01-git-folders.md`](01-git-folders.md) | 1 |
| 2 | Bundles: what & why | [`02-bundles-intro.md`](02-bundles-intro.md) | 3 |
| 3 | `databricks.yml` structure ⭐ | [`03-databricks-yml.md`](03-databricks-yml.md) | 2, 3 |
| 4 | Variables & overrides ⭐⭐ | [`04-variables-overrides.md`](04-variables-overrides.md) | 2 |
| 5 | Targets & deployment modes ⭐⭐ | [`05-targets-modes.md`](05-targets-modes.md) | 2, 3 |
| 6 | The Databricks CLI ⭐ | [`06-cli-commands.md`](06-cli-commands.md) | 4 |
| 7 | End-to-end CI/CD workflow | [`07-cicd-workflow.md`](07-cicd-workflow.md) | 4 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## Where the questions concentrate

Three of four objectives are about **bundles**. Only one is about Git Folders. Weight your study accordingly:

1. **Deployment modes** (file 05) — `mode: development` vs. `mode: production` have very specific, enumerable behaviors. Highest-value single topic.
2. **Variables and their precedence** (file 04) — objective 2 is entirely about "variables and overrides."
3. **CLI bundle commands** (file 06) — objective 4 names **validate, deploy, and manage** explicitly.
4. **Git Folders operations** (file 01) — one objective, straightforward.

> ⭐ The official sample questions include one whose keyed answer is: *"Use DABs to define resources and code assets, version them in Git, and promote deployments across environments through automated CI/CD actions."* That sentence is essentially this whole domain in miniature.

## Suggested study order

1. **Git first (it's self-contained):** 01
2. **Bundles build up:** 02 → 03 → 04 → 05
3. **Automation:** 06 → 07
4. `CHEATSHEET.md`, then `SELF-CHECK.md`

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [Git folders](https://docs.databricks.com/aws/en/repos/) · [Git operations](https://docs.databricks.com/aws/en/repos/git-operations-with-repos) · [Git setup](https://docs.databricks.com/aws/en/repos/repos-setup)
- [Bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/) · [Configuration reference](https://docs.databricks.com/aws/en/dev-tools/bundles/settings) · [Variables](https://docs.databricks.com/aws/en/dev-tools/bundles/variables) · [Deployment modes](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes)
- [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/) · [Bundle commands](https://docs.databricks.com/aws/en/dev-tools/cli/bundle-commands) · [CI/CD](https://docs.databricks.com/aws/en/dev-tools/ci-cd/)

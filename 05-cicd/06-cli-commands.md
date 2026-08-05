# 5.6 — The Databricks CLI ⭐

> **Objective:** Understand the **Databricks CLI** to **validate, deploy, and manage** Declarative Automation Bundles and other workspace assets in **automated CI/CD workflows**.

The objective names three verbs: **validate, deploy, manage**.

---

## What the CLI is

> "Allows you to interact with the Databricks platform from your **local terminal or automation scripts**." It's a **wrapper around the Databricks REST API**, enabling management of workspace and account objects.

```bash
databricks clusters get 1234-567890-a12bcde3
```

### Version types ⭐

| Version | Status |
|---|---|
| ⭐ **1.0.0+** | **Generally Available** |
| **0.205–0.299** | Public Preview |
| ⚠️ **0.18 and below** | ⭐ **Legacy — unsupported** |

> ⭐ **Bundles require the modern CLI (0.205+).** The legacy 0.18-and-below CLI does not support bundles at all.

### Authentication

- Configure **authentication methods** and **configuration profiles** to switch between CLI settings
- Select a profile with ⭐ **`-p` / `--profile`**

---

## The core bundle commands ⭐⭐

### `databricks bundle validate` ⭐

```bash
databricks bundle validate [flags]
databricks bundle validate --output json
```

**Verifies bundle configuration syntax** and outputs bundle identity details — name, target, workspace, and validation status.

> ⭐⭐ **Always the first step in a CI pipeline.** It's also how you confirm **variables and substitutions resolve correctly** (`04-variables-overrides.md`).

### `databricks bundle deploy` ⭐

```bash
databricks bundle deploy --target prod
```

**Deploys bundles to remote workspaces.**

| Flag | Purpose |
|---|---|
| ⭐ **`-t, --target`** | Specify the deployment target |
| ⭐ **`--auto-approve`** | ⭐ **Skip interactive confirmations** — essential in automation |
| ⭐ **`-c, --cluster-id`** | Override the cluster (⚠️ **development mode only**) |
| **`--fail-on-active-runs`** | Error if jobs/pipelines are currently running |
| ⭐ **`--force`** | ⭐ **Override Git branch validation** (production mode) |
| **`--force-lock`** | Force lock acquisition if stale |
| ⚠️ **`--select`** | Deploy specific resources only — ⭐ **"not recommended for production"** |

### `databricks bundle run` ⭐

```bash
databricks bundle run daily_etl --target dev
```

**Executes jobs, pipelines, apps, or scripts** from the bundle, referenced by their **resource key**.

| Flag | Purpose |
|---|---|
| **`--params`** | Job parameters as **k=v pairs** |
| **`--only`** | Run specific tasks; **`+` prefix/suffix includes dependencies** |
| **`--full-refresh-all`** | ⭐ **Pipelines:** reset and recompute all tables |
| **`--validate-only`** | Pipelines: check correctness |
| **`--no-wait`** | Don't await completion |
| **`--restart`** | Restart if already running |

### `databricks bundle destroy` ⭐

```bash
databricks bundle destroy --target dev --auto-approve
```

⚠️ **Permanently removes deployed jobs, pipelines, and artifacts.**

Flags: **`--auto-approve`**, **`--force-lock`**.

### `databricks bundle plan`

```bash
databricks bundle plan
```

⭐ **Displays deployment actions without making changes** — previews resource modifications before deploying.

> ⭐ Think `terraform plan`. Useful as a CI step on pull requests.

### `databricks bundle summary`

Outputs **bundle identity and resource details with deep links** into the workspace.

---

## Project & schema commands

### `databricks bundle init`

```bash
databricks bundle init [TEMPLATE_PATH]
```

Creates a **new bundle from a template**. Flags: `--branch`, `--config-file` (JSON template parameters), `--output-dir`.

### `databricks bundle schema`

Displays the **JSON Schema** for bundle configuration — used for editor autocomplete/validation.

### `databricks bundle sync`

**One-way file synchronization from local to remote workspace.** Flags: `--dry-run`, ⭐ **`--watch`** (monitor for local changes), `--full`.

### `databricks bundle open`

Navigates to a bundle resource **in the workspace UI**. Flag: `--force-pull`.

---

## Adopting existing resources ⭐

### `databricks bundle generate`

```bash
databricks bundle generate job --existing-job-id 1234
```

⭐ **Creates bundle configuration FROM existing workspace resources** — the migration path for teams with jobs already built in the UI.

**Subcommands:** `app` · `dashboard` · `genie-space` · **`job`** · **`pipeline`**
**Flags:** `--bind` (auto-bind to the existing resource), `-f/--force`, `--existing-[resource]-id/name`

### `databricks bundle deployment bind` ⭐

```bash
databricks bundle deployment bind daily_etl 1234
```

⭐ **Links a bundle-defined resource to an EXISTING workspace resource**, "**preserving existing data** while bringing resources under bundle management."

### `databricks bundle deployment unbind`

Removes the linkage between bundle and remote resource.

### `databricks bundle deployment migrate`

Transitions bundles from **Terraform to the direct deployment engine**.

> ⭐ **`generate` + `bind` is the standard adoption story:** generate YAML from what exists, bind it so deployment **takes over rather than recreating**.

---

## Global flags ⭐

| Flag | Purpose |
|---|---|
| ⭐ **`-p, --profile`** | Databricks config profile |
| ⭐ **`-t, --target`** | Bundle target |
| ⭐ **`--var`** | ⭐ **Override bundle variables** (highest precedence) |
| **`--debug`** | Debug logging |
| **`-o, --output`** | Output format (**text/json**) |

---

## The CI/CD command sequence ⭐⭐

```bash
# 1. VALIDATE — syntax and variable resolution
databricks bundle validate --target prod

# 2. PLAN (optional) — preview changes, great on PRs
databricks bundle plan --target prod

# 3. DEPLOY — non-interactive for automation
databricks bundle deploy --target prod --auto-approve

# 4. RUN — trigger a job/pipeline
databricks bundle run daily_etl --target prod
```

> ⭐⭐ **`validate → deploy → run`** is the sequence to remember; it maps directly onto objective 4's "validate, deploy, and manage."

---

## 🔑 Remember

- ⭐ The CLI is a **wrapper around the REST API**; **1.0.0+ = GA**, **0.18 and below = legacy/unsupported**
- ⭐⭐ Core sequence: **`validate` → `deploy` → `run`**
- ⭐ **`bundle validate`** checks syntax **and variable/substitution resolution**; `--output json`
- ⭐ **`bundle deploy`** with ⭐ **`--target`** and ⭐ **`--auto-approve`** (non-interactive for CI)
- ⭐ **`--force`** overrides **Git branch validation** in production mode
- ⭐ **`--cluster-id` override works in development mode only**
- ⚠️ **`--select` is "not recommended for production"**
- ⭐ **`bundle run <resource-key>`** executes a job/pipeline; **`--full-refresh-all`** for pipelines
- ⭐ **`bundle plan`** previews changes without applying them
- ⚠️ **`bundle destroy`** permanently removes deployed resources
- **`bundle init`** = from template · **`bundle summary`** = identity + deep links · **`bundle schema`** = JSON Schema
- ⭐ **`bundle generate`** creates config **from existing resources**; ⭐ **`deployment bind`** links to an existing resource **preserving its data**
- Global flags: ⭐ **`-p/--profile`, `-t/--target`, `--var`, `-o/--output`**
